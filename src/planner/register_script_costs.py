"""Candidate generation for the register DP (register_authority_specs.md S4.4).

Turns the frame + span chain into a chain of DPSpans: per sounding voice, the octave-seat
candidates its material admits (register.skeleton.octave_seats over the seat window), the home
converted from SOUNDING-CENTRE space to SEAT space (root-anchor), the per-candidate
sounding-surface window (reserving CHROMATIC_RAISE_SEMITONES + ORNAMENT_HEADROOM_ST on the
ceiling, design S12 risk 5), and the event target where an event span pulls a voice. The DP
core (register_script_solve) reads voices/candidates/home_seat/event_target; the assembly reads
bars/window. Genre-branched: figurations yield fig+walk voices; the imitative chain yields
entry/episode spans over a moderate default reach (the exact material reach is an S3/S4 concern,
kept simple while the script is dark).
"""
from dataclasses import dataclass, field

from common.constants import CHROMATIC_RAISE_SEMITONES, ORNAMENT_HEADROOM_ST
from common.domain import EntrySpec, EpisodeSpec, FigurationSpec, Scoring
from common.domain_register import RegisterFrame
from common.voice_layout import from_scoring
from register.seat_window import cell_reach, fig_seat_window
from register.skeleton import octave_seats
from register.span_frame import span_roles

_SEMITONES_PER_OCTAVE: int = 12
_STEPS_PER_OCTAVE: int = 7                 # diatonic steps in an octave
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
    return round(steps * _SEMITONES_PER_OCTAVE / _STEPS_PER_OCTAVE)


def voice_candidates(*, voice: int, home_centre: float, reach: tuple[int, int],
                     frame_key: str, scoring: Scoring) -> tuple[tuple[int, ...], int, dict]:
    """(candidates, home_seat, windows) for one voice: octave seats its reach admits, the home
    converted to seat space, and the sounding-surface window per candidate."""
    inst = scoring.assignments[voice]
    up, down = reach
    max_offset, seat_low, seat_high = fig_seat_window(fig_inst=inst, up=up, down=down)
    seats = octave_seats(1, frame_key, max_offset, seat_low, seat_high)
    candidates = tuple(root_midi for _octave, root_midi in seats) or (
        min(max(round(home_centre), inst.sounding_low), inst.sounding_high),)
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


def _figuration_span(*, fg: FigurationSpec, frame: RegisterFrame, scoring: Scoring,
                     layout) -> DPSpan:
    roles = span_roles(spec=fg, layout=layout)
    reach = cell_reach(fg.spun_cell.intervals) if fg.spun_cell is not None else (0, 0)
    bars = tuple(range(fg.start_bar, fg.start_bar + fg.bars))
    cands, homes, windows = {}, {}, {}
    for voice, vreach in ((roles.fig_voice, reach), (roles.walk_voice, _DEFAULT_REACH)):
        c, h, w = voice_candidates(voice=voice, home_centre=frame.home[voice].centre,
                                   reach=vreach, frame_key=fg.from_key, scoring=scoring)
        cands[voice], homes[voice], windows[voice] = c, h, w
    return DPSpan(bars=bars, voices=tuple(sorted(cands)), candidates=cands,
                  home_seat=homes, window=windows)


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
                   entries: list[EntrySpec], episodes: list[EpisodeSpec],
                   scoring: Scoring) -> tuple[DPSpan, ...]:
    """The DP problem for the piece: one DPSpan per span, ordered by first bar."""
    voices = tuple(sorted(scoring.assignments))
    if figurations:
        layout = from_scoring(scoring=scoring)
        spans = [_figuration_span(fg=fg, frame=frame, scoring=scoring, layout=layout)
                 for fg in figurations]
    else:
        spans = [_material_span(start_bar=e.bar, bars=e.entry_bars, key=e.local_key,
                                voices=(e.lead_voice,), frame=frame, scoring=scoring)
                 for e in entries]
        spans += [_material_span(start_bar=ep.start_bar, bars=ep.bars, key=ep.from_key,
                                 voices=voices, frame=frame, scoring=scoring)
                  for ep in episodes]
    return tuple(sorted(spans, key=lambda s: s.bars[0]))
