"""Candidate generation for the register DP (register_authority_specs.md S4.4).

Turns the frame + span chain into a chain of DPSpans: per sounding voice, the octave-seat
candidates its material admits (register.skeleton.octave_seats over the seat window), the home
converted from SOUNDING-CENTRE space to SEAT space (root-anchor), the per-candidate
sounding-surface window (reserving CHROMATIC_RAISE_SEMITONES + ORNAMENT_HEADROOM_ST on the
ceiling, design S12 risk 5), and the event target where an event span pulls a voice. The DP
core (register_script_solve) reads voices/candidates/home_seat/event_target; the assembly reads
bars/window. Genre-branched: figuration spans yield ONE DPSpan PER BAR (S2, S13.7) -- candidates
from the bar's own chord root (`root_degree_in_frame(slot_at(grid, bar))`), so the per-bar node
cost `|seat-home|` + edge cost `|seat-prev_bar|` IS the state joint cost the render seats to a
zero-distance winner; the imitative chain yields per-span entry/episode DPSpans over a moderate
default reach (tonic-anchored, unchanged -- the exact material reach is an S3/S4 concern).

The figuration walk's per-bar nodes, the TACET node and the chain assembler (`build_dp_spans`) live in
`planner.register_script_costs_spans` since A3b (M008, critique 2's n5); this module keeps the candidate core and
the imitative span builders (`entry_span`, `episode_span`), which the assembler reads.
"""
from collections.abc import Callable, Mapping

from dataclasses import dataclass, field

from common.constants import CHROMATIC_RAISE_SEMITONES, DIATONIC_DEGREE_COUNT, ORNAMENT_HEADROOM_ST
from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GeneratedSubjectPair,
                           Instrument, Scoring)
from common.domain_register import RegisterFrame
from planner.entry_line_seats import line_home_seat, line_seats, voice_compass
from planner.entry_material_line import entry_line
from planner.episode_band_seats import episode_bands
from register.seat_window import fig_seat_window
from register.skeleton import octave_seats

_SEMITONES_PER_OCTAVE: int = 12
_LATE_SINGLETON: str = "late_singleton"


@dataclass(frozen=True)
class DPSpan:
    bars: tuple[int, ...]                          # 1-based bars this span fills
    voices: tuple[int, ...]                        # sounding voices, ascending; EMPTY on a tacet node
    candidates: dict[int, tuple[int, ...]]         # voice -> ordered seat candidates (root MIDI)
    home_seat: dict[int, int]                      # voice -> home in SEAT space
    window: dict[int, dict[int, tuple[int, int]]]  # voice -> seat -> (lo, hi) sounding-surface
    event_target: dict[int, int] = field(default_factory=dict)  # voice -> event seat target
    # voice -> the frame's apex CEILING (S4.1 apex supremacy: a corridor-shaped voice sounds
    # below it everywhere). Empty where the span's window is not the material's real extent, so
    # a ceiling read off it would price a fiction.
    ceiling: dict[int, int] = field(default_factory=dict)
    # The S1.0 hooks (prelude_voices.md S4.3 DPSpan and S4.5, S10 C11); the figuration walk sets
    # `admissible` to the frame's apex rule (C29) and, on a spun span, A1's clearance of its runner (S1.3),
    # the rest wait for a later stage. Each sees read-only seats {voice: seat}. `admissible` returns the names of the rows one node
    # FAILS (() = admissible; None = the whole candidate product), so a refusal can name them.
    # `edge_admissible` judges one transition, the previous span's seats then this span's (None = every
    # transition) -- EVERY consecutive pair, a tacet gap included, so it must allow a pair in which the
    # voices it reads are absent. `free_voices` names the voices whose NODE cost counts here (None =
    # every voice) -- its reader is S2's secondary window node, whose outer seats ride as context already
    # priced at their own nodes (prelude_voices.md S4.5). The solver refuses a span
    # they leave empty by name (L030, RQ12).
    admissible: Callable[[Mapping[int, int]], tuple[str, ...]] | None = None
    edge_admissible: Callable[[Mapping[int, int], Mapping[int, int]], bool] | None = None
    free_voices: tuple[int, ...] | None = None
    # A JOINT secondary node's chord window in its bar (S2.12, KB3.8a.2, `planner.register_secondary_nodes`): 0 for
    # every other node; at w >= 1 the principal is carried and the node's FREE voices are its secondaries, the voices
    # `assemble_script` writes into the script's later windows. `secondaries` names the joint node's secondaries
    # (empty on every other node), so a reader that cannot yet handle a joint chain refuses it by name.
    chord_window: int = 0
    secondaries: tuple[int, ...] = ()
    # The NAMES of the edge rows a transition fails (`planner.register_companion_edges`), beside `edge_admissible`'s
    # verdict, so a span no transition reaches is refused naming which (None: the verdict alone).
    edge_rows: Callable[[Mapping[int, int], Mapping[int, int]], tuple[str, ...]] | None = None

    def __post_init__(self) -> None:
        assert self.free_voices is None or (
            set(self.free_voices) <= set(self.voices) and len(set(self.free_voices)) == len(self.free_voices)), (
            f"DPSpan bars {self.bars}: free_voices {self.free_voices} must name distinct voices the span seats "
            f"{self.voices} -- a node cost counts each placed voice at most once.")
        assert set(self.secondaries) <= set(self.voices) and (self.chord_window == 0 or (
            self.secondaries and self.free_voices == self.secondaries and len(self.bars) == 1)), (
            f"DPSpan bars {self.bars}: chord window {self.chord_window} with secondaries {self.secondaries} and free "
            f"voices {self.free_voices} -- a later window is a one-bar joint node whose free voices are its secondaries")


def edge_failures(*, span: DPSpan, prevs: list[Mapping[int, int]], curs: list[Mapping[int, int]]) -> list[str]:
    """The edge rows any (previous, current) seat pair into *span* fails, sorted -- the no-transition refusal's
    evidence; empty where the span names none (`DPSpan.edge_rows`)."""
    if span.edge_rows is None:
        return []
    return sorted({row for prev in prevs for cur in curs for row in span.edge_rows(prev, cur)})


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
    return (candidates, clamped_home(home_centre=home_centre, reach=reach, candidates=candidates),
            seat_windows(candidates=candidates, reach=reach, inst=inst))


def clamped_home(*, home_centre: float, reach: tuple[int, int], candidates: tuple[int, ...]) -> int:
    """The home converted to SEAT space -- the sounding centre less half the reach's up/down imbalance -- and
    clamped into the candidates' span, so a node cost never reads a home the set cannot reach. Stated once for
    `voice_candidates` and the S1.3 dark reporter's render-set diagnostic (`tools/nvoice_s1_3_plan.py`), which
    re-seats the walk on the render's compass set -- the widening S1.3 measured and rejected -- by this clamp."""
    return min(max(round(home_centre) - _reach_semitones(reach[0] - reach[1]) // 2, min(candidates)), max(candidates))


def apex_hook(*, frame: RegisterFrame, voice: int, bar: int,
              window: Mapping[int, tuple[int, int]]) -> Callable[[Mapping[int, int]], tuple[str, ...]]:
    """A figuration node's apex `admissible` row for *voice* (S1.0 C29): the apex-supremacy row a seat fails, by
    the frame's own rule -- the walk's (`register_script_costs_spans.figuration_bars`) and a secondary's
    (`planner.register_secondary_nodes`, KB3.8a.2)."""
    return lambda seats: (
        (f"apex_supremacy v{voice} bar {bar}",)
        if frame.breaks_apex(voice=voice, bar=bar, hi=window[seats[voice]][1]) else ())


def walk_home_centre(*, spec: FigurationSpec) -> float:
    """The figuration WALK's home in sounding-centre space: its planned texture's PRINCIPAL seat target, the
    Form's target lifted by the principal lift when the walk is the upper line (`register.span_frame.seat_target`,
    S3.3) -- the ear-tuned, known-clear register (operator ruling 2026-08-27, `register_script_costs_spans.figuration_bars`). Stated once for
    every reader of a walk span's home (the S1.3 reporter's render-set diagnostic too)."""
    assert spec.texture is not None, (
        f"the span at bar {spec.start_bar} carries no planned texture, so its walk has no seat target; every span "
        f"of a spun Form is stamped by planner.texture_plan before the register plan (L021)")
    return float(spec.texture.principal_target)


def seat_windows(*, candidates: tuple[int, ...], reach: tuple[int, int],
                 inst: Instrument) -> dict[int, tuple[int, int]]:
    """Each root seat's sounding-surface window (lo, hi) at *reach* (diatonic steps up, down), in compass.
    hi is the MATERIAL sounding top; the reserve is headroom kept BELOW the compass ceiling (design S4.1:
    `hi` reserves +1/+2 for a raised/ornamented sounding surface -- so the cap is lowered by the reserve,
    not the top raised). S1 reserves conservatively on every window."""
    up_st, down_st = _reach_semitones(reach[0]), _reach_semitones(reach[1])
    ceiling = inst.sounding_high - (ORNAMENT_HEADROOM_ST + CHROMATIC_RAISE_SEMITONES)
    return {seat: (max(seat - down_st, inst.sounding_low), min(seat + up_st, ceiling)) for seat in candidates}


def episode_span(*, episode: EpisodeSpec, frame: RegisterFrame, scoring: Scoring) -> DPSpan:
    """One episode's DPSpan, its window the width of the band its renderers seat into.

    The authored `_DEFAULT_REACH` claimed a 6-semitone window against a 9-semitone realised span
    and left 65% of an episode's notes outside it (#0515), so no compass, apex or seam proof over
    an episode meant anything and its seat was stated in a different space from the entry beside
    it. `episode_band_seats` carries the honest width to a chord-ROOT seat, which is the entry's
    space too. Its docstring holds the measurements, including the one that refuted building the
    window from the skeleton.

    The HOME is still `round(frame.home[v].centre)`, unconverted, and the residual is exactly
    that (#0515, 2026-09-22). Five inventions, 74 episode-voices: with the band keeping its place
    the window is 29% outside, and seating each episode at the octave its own band sits in would
    be 20% -- so the 9 points left are the DP choosing a different octave from `_compute_register`.
    Converting the home through the band's centre offset by `line_home_seat` (the entry's own
    conversion, and the fix this finding named on the day it was filed) was BUILT and MEASURED
    here: it is a NO-OP -- 29% before and after, and the same 14 boundary reach rows -- because
    the offset is under 6 semitones, the candidates are 12 apart, and the DP's continuity edge
    decides the octave. It is not kept, so nothing here implies it.

    Closing the last 9 points means pinning the episode to the band's octave, which surrenders
    the DP's octave choice to `episode_planner_register._compute_register` -- the second arc
    interpolation this authority exists to REPLACE. That is S3's design question, not a defect."""
    seats_by_voice = episode_bands(episode=episode, scoring=scoring)
    cands = {v: tuple(root for root, _lo, _hi in seats) for v, seats in seats_by_voice.items()}
    return DPSpan(
        bars=tuple(range(episode.start_bar, episode.start_bar + episode.bars)),
        voices=tuple(sorted(cands)), candidates=cands,
        home_seat={v: round(frame.home[v].centre) for v in cands},
        window={v: {root: (lo, hi) for root, lo, hi in seats}
                for v, seats in seats_by_voice.items()},
        ceiling=_corridor_ceilings(frame=frame, voices=cands))


def entry_span(*, entry: EntrySpec, pair: GeneratedSubjectPair, frame: RegisterFrame,
                scoring: Scoring) -> DPSpan:
    """One entry's DPSpan: EVERY voice the entry sounds, each seated on its OWN LINE.

    Two things the S1 shape did not do. It placed the LEAD alone, so the plan had nothing to
    say about the second hand at an entry bar -- on invention C/1000 seventeen of seventy-three
    sounding bar-voices had no planned window, every one of them a counter-line, and the gap
    between the hands is exactly what the ear reports (#0466). And it claimed the authored
    default reach, which on two hands leaves ONE root octave per voice per key: a plan with one
    candidate places nothing. The seats here are the line's own (`entry_line_seats`), so the
    window is what the entry will actually sound and the DP chooses among the octaves that fit.

    The voice set is the entry's `octaves` keys -- the plan's own record of which voices it
    sounds (L025)."""
    cands, homes, windows = {}, {}, {}
    for voice in sorted(entry.octaves):
        degrees, pitch_levels = entry_line(
            pair=pair, treatment=entry.treatment, voice_is_lead=voice == entry.lead_voice,
        )
        seats = line_seats(degrees=degrees, pitch_levels=pitch_levels, key=entry.local_key,
                           compass=voice_compass(scoring=scoring, voice=voice))
        assert seats, (
            f"entry bar {entry.bar} voice {voice}: no octave sounds its {entry.treatment} line "
            f"inside the instrument ({voice_compass(scoring=scoring, voice=voice)}) in "
            f"{entry.local_key!r} -- the line is wider than the hand, which the subject draw "
            f"owns (L030), never a clamped placement here")
        cands[voice] = tuple(first for first, _lo, _hi in seats)
        homes[voice] = line_home_seat(seats=seats, home_centre=frame.home[voice].centre)
        windows[voice] = {first: (lo, hi) for first, lo, hi in seats}
    return DPSpan(bars=tuple(range(entry.bar, entry.bar + entry.entry_bars)),
                  voices=tuple(sorted(entry.octaves)), candidates=cands, home_seat=homes,
                  window=windows, ceiling=_corridor_ceilings(frame=frame, voices=cands))


def _corridor_ceilings(*, frame: RegisterFrame, voices) -> dict[int, int]:
    """The apex ceiling each CORRIDOR-shaped voice sounds below (S4.1 apex supremacy).

    A `late_singleton` voice is exempt: its apex is a tight window it is allowed to reach
    INSIDE (`plan_invariants_register._apex`), so a flat ceiling would forbid the one bar the
    shape exists for. Its own rule is range-dependent and stays with the invariant."""
    return {v: frame.apex.midi_by_voice[v] for v in voices
            if frame.shape[v] != _LATE_SINGLETON}
