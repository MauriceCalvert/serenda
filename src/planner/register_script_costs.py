"""Candidate generation for the register DP (register_authority_specs.md S4.4).

Turns the frame + span chain into a chain of DPSpans: per sounding voice, the octave-seat
candidates its material admits (register.skeleton.octave_seats over the seat window), the home
converted from SOUNDING-CENTRE space to SEAT space (root-anchor), the per-candidate
sounding-surface window (reserving CHROMATIC_RAISE_SEMITONES + ORNAMENT_HEADROOM_ST on the
ceiling, design S12 risk 5), and the event target where an event span pulls a voice. The DP
core (register_script_solve) reads voices/candidates/home_seat/event_target; the assembly reads
bars/window. Genre-branched: figuration spans yield ONE DPSpan PER BAR (S2, S13.7) -- candidates
from the bar's own chord root (`_root_degree_in_frame(slot_at(grid, bar))`), so the per-bar node
cost `|seat-home|` + edge cost `|seat-prev_bar|` IS the state joint cost the render seats to a
zero-distance winner; the imitative chain yields per-span entry/episode DPSpans over a moderate
default reach (tonic-anchored, unchanged -- the exact material reach is an S3/S4 concern).
"""
from fractions import Fraction

from dataclasses import dataclass, field

from common.constants import (BASS_LED_SUPPORT_LIFT, CHROMATIC_RAISE_SEMITONES,
                              DIATONIC_DEGREE_COUNT, ORNAMENT_HEADROOM_ST)
from common.domain import EntrySpec, EpisodeSpec, FigurationSpec, HarmonicGrid, Scoring
from common.domain_register import RegisterFrame
from common.voice_layout import from_scoring
from register.seat_window import fig_seat_window
from register.skeleton import _root_degree_in_frame, octave_seats
from register.span_frame import span_roles
from theory.grid_harmony import slot_at

_SEMITONES_PER_OCTAVE: int = 12
_DEFAULT_REACH: tuple[int, int] = (2, 2)   # moderate melodic ambitus for a non-figuration voice


@dataclass(frozen=True)
class DPSpan:
    bars: tuple[int, ...]                          # 1-based bars this span fills
    voices: tuple[int, ...]                        # sounding voices, ascending
    candidates: dict[int, tuple[int, ...]]         # voice -> ordered seat candidates (root MIDI)
    home_seat: dict[int, int]                      # voice -> home in SEAT space
    window: dict[int, dict[int, tuple[int, int]]]  # voice -> seat -> (lo, hi) sounding-surface
    event_target: dict[int, int] = field(default_factory=dict)  # voice -> event seat target


def _reach_semitones(steps: int) -> int:
    return round(steps * _SEMITONES_PER_OCTAVE / DIATONIC_DEGREE_COUNT)


def voice_candidates(*, voice: int, home_centre: float, reach: tuple[int, int],
                     frame_key: str, scoring: Scoring,
                     root_degree: int = 1) -> tuple[tuple[int, ...], int, dict]:
    """(candidates, home_seat, windows) for one voice: octave seats its reach admits over the
    bar's chord root (`root_degree`, 1=tonic default for the tonic-anchored imitative chain), the
    home converted to seat space, and the sounding-surface window per candidate."""
    inst = scoring.assignments[voice]
    up, down = reach
    max_offset, seat_low, seat_high = fig_seat_window(fig_inst=inst, up=up, down=down)
    seats = octave_seats(root_degree, frame_key, max_offset, seat_low, seat_high)
    assert seats, (
        f"voice_candidates v{voice}: octave_seats found NO root-{root_degree} octave in "
        f"{frame_key!r} that fits reach {reach} within the seat window [{seat_low}, {seat_high}] "
        f"(max_offset {max_offset}) -- the DP has no chord-root seat to place here. Infeasibility "
        f"is owned by the L030 ladder refusal or a deliberate rung, never papered over with a "
        f"fabricated non-root candidate (finding #0336).")
    candidates = tuple(root_midi for _octave, root_midi in seats)
    offset = _reach_semitones(up - down) // 2
    home_seat = min(max(round(home_centre) - offset, min(candidates)), max(candidates))
    up_st, down_st = _reach_semitones(up), _reach_semitones(down)
    # hi is the MATERIAL sounding top; the reserve is headroom kept BELOW the compass ceiling
    # (design S4.1: `hi` reserves +1/+2 for a raised/ornamented sounding surface -- so the cap
    # is lowered by the reserve, not the top raised). S1 reserves conservatively on every window.
    ceiling = inst.sounding_high - (ORNAMENT_HEADROOM_ST + CHROMATIC_RAISE_SEMITONES)
    windows = {seat: (max(seat - down_st, inst.sounding_low), min(seat + up_st, ceiling))
               for seat in candidates}
    return candidates, home_seat, windows


def _figuration_bars(*, fg: FigurationSpec, scoring: Scoring, layout,
                     grid: HarmonicGrid, bar_length: Fraction) -> list[DPSpan]:
    """One DPSpan PER BAR for the WALK voice ONLY (S2 S13.7): the figure keeps its trajectory, so
    only the walk/support voice is scripted. Placing ONLY the walk is load-bearing -- the DP's
    continuity edge couples consecutive bars that share the walk's voice INDEX, so WITHIN a
    carrier-tenure the walk is continuous (the owed-ears seam fix) and AT a carrier swap the walk
    changes index, the edge DROPS, and the incoming walk seats at its own ear-tuned home (the
    deliberate swap register event, clear of the migrated figure). Placing the unused figure thread
    too would edge-couple its seat into the walk's and drag the bass-led walk off its home. Each
    bar's candidates come from ITS OWN chord root (render seats a zero-distance winner); the walk is
    anchored at its EAR-TUNED home -- `walk_target` + the bass-led lift, the known-clear register
    (operator ruling 2026-08-27: the frame's per-voice home is the FIGURE home and sits the bass-led
    walk too low to clear the figure)."""
    roles = span_roles(spec=fg, layout=layout)
    walk = roles.walk_voice
    walk_home = float(roles.walk_target + (0 if roles.fig_is_upper else BASS_LED_SUPPORT_LIFT))
    out: list[DPSpan] = []
    for bar in range(fg.start_bar, fg.start_bar + fg.bars):
        slot = slot_at(grid=grid, onset=(bar - 1) * bar_length)
        root_degree = _root_degree_in_frame(slot=slot, frame_key=fg.from_key)
        c, h, w = voice_candidates(voice=walk, home_centre=walk_home, reach=_DEFAULT_REACH,
                                   frame_key=fg.from_key, root_degree=root_degree, scoring=scoring)
        out.append(DPSpan(bars=(bar,), voices=(walk,), candidates={walk: c},
                          home_seat={walk: h}, window={walk: w}))
    return out


def _material_span(*, start_bar: int, bars: int, key: str, voices: tuple[int, ...],
                   frame: RegisterFrame, scoring: Scoring) -> DPSpan:
    cands, homes, windows = {}, {}, {}
    for voice in voices:
        c, h, w = voice_candidates(voice=voice, home_centre=frame.home[voice].centre,
                                   reach=_DEFAULT_REACH, frame_key=key, scoring=scoring)
        cands[voice], homes[voice], windows[voice] = c, h, w
    return DPSpan(bars=tuple(range(start_bar, start_bar + bars)), voices=tuple(sorted(voices)),
                  candidates=cands, home_seat=homes, window=windows)


def build_dp_spans(*, frame: RegisterFrame, figurations: list[FigurationSpec],
                   entries: list[EntrySpec], episodes: list[EpisodeSpec], grid: HarmonicGrid,
                   scoring: Scoring, bar_length: Fraction) -> tuple[DPSpan, ...]:
    """The DP problem for the piece, ordered by first bar: figuration spans are tiled per BAR
    (S2), the imitative chain stays per-span (dark until S3/S4)."""
    voices = tuple(sorted(scoring.assignments))
    if figurations:
        layout = from_scoring(scoring=scoring)
        spans = [dps for fg in figurations
                 for dps in _figuration_bars(fg=fg, scoring=scoring, layout=layout,
                                              grid=grid, bar_length=bar_length)]
    else:
        spans = [_material_span(start_bar=e.bar, bars=e.entry_bars, key=e.local_key,
                                voices=(e.lead_voice,), frame=frame, scoring=scoring)
                 for e in entries]
        spans += [_material_span(start_bar=ep.start_bar, bars=ep.bars, key=ep.from_key,
                                 voices=voices, frame=frame, scoring=scoring)
                  for ep in episodes]
    return tuple(sorted(spans, key=lambda s: s.bars[0]))
