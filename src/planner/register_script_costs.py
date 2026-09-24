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

A bar whose walk voice is TACET (a D.solo span's non-runner, prelude_voices.md S10 S1.4) is one
VOICELESS node (`tacet_nodes`): one empty state at cost 0, sharing no voice with either neighbour, so
no seam edge crosses it and the assembly leaves its bars None. Stated at S1.4 R for the dark reporter;
`_figuration_bars` builds it since S1.4 B3, reading the T seat off the span's planned texture.
"""
from collections.abc import Callable, Mapping
from fractions import Fraction

from dataclasses import dataclass, field

from common.constants import (BASS_LED_SUPPORT_LIFT, CHROMATIC_RAISE_SEMITONES,
                              DIATONIC_DEGREE_COUNT, ORNAMENT_HEADROOM_ST)
from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GeneratedSubjectPair,
                           HarmonicGrid, Instrument, Scoring)
from common.domain_register import RegisterFrame
from common.voice_layout import from_scoring
from planner.entry_line_seats import line_home_seat, line_seats, voice_compass
from planner.entry_material_line import entry_line
from planner.episode_band_seats import episode_bands
from planner.register_principal_clearance import compose_admissible, principal_runner_hook, runner_roots
from register.seat_window import fig_seat_window
from register.skeleton import root_degree_in_frame, octave_seats
from register.span_frame import SpanRoles, span_roles
from theory.grid_harmony import slot_at

_SEMITONES_PER_OCTAVE: int = 12
_LATE_SINGLETON: str = "late_singleton"
# The reach a FIGURATION span's walk voice claims. Both imitative span kinds read their own
# bound now -- the entry its line's extent, the episode the band its renderers seat into -- so
# this authored default no longer stands in for a line anywhere.
_DEFAULT_REACH: tuple[int, int] = (2, 2)   # moderate melodic ambitus for a non-figuration voice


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

    def __post_init__(self) -> None:
        assert self.free_voices is None or (
            set(self.free_voices) <= set(self.voices) and len(set(self.free_voices)) == len(self.free_voices)), (
            f"DPSpan bars {self.bars}: free_voices {self.free_voices} must name distinct voices the span seats "
            f"{self.voices} -- a node cost counts each placed voice at most once.")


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


def walk_home_centre(*, roles: SpanRoles) -> float:
    """The figuration WALK's home in sounding-centre space: `walk_target`, plus BASS_LED_SUPPORT_LIFT when the walk
    is the upper voice -- the ear-tuned, known-clear register (operator ruling 2026-08-27, `_figuration_bars`).
    Stated once for every reader of a walk span's home (the S1.3 reporter's render-set diagnostic too)."""
    return float(roles.walk_target + (0 if roles.fig_is_upper else BASS_LED_SUPPORT_LIFT))


def seat_windows(*, candidates: tuple[int, ...], reach: tuple[int, int],
                 inst: Instrument) -> dict[int, tuple[int, int]]:
    """Each root seat's sounding-surface window (lo, hi) at *reach* (diatonic steps up, down), in compass.
    hi is the MATERIAL sounding top; the reserve is headroom kept BELOW the compass ceiling (design S4.1:
    `hi` reserves +1/+2 for a raised/ornamented sounding surface -- so the cap is lowered by the reserve,
    not the top raised). S1 reserves conservatively on every window."""
    up_st, down_st = _reach_semitones(reach[0]), _reach_semitones(reach[1])
    ceiling = inst.sounding_high - (ORNAMENT_HEADROOM_ST + CHROMATIC_RAISE_SEMITONES)
    return {seat: (max(seat - down_st, inst.sounding_low), min(seat + up_st, ceiling)) for seat in candidates}


def _figuration_bars(*, fg: FigurationSpec, frame: RegisterFrame, scoring: Scoring, layout,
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
    walk too low to clear the figure). A seat whose window passes the frame's apex is INADMISSIBLE where it is
    chosen (`_apex_hook`, S1.0 C29): the ladder's rung 1, which trimmed every bar's top seat when one bar
    broke the apex, never has to. On a SPUN span a seat that does not clear its runner by the ruled gap, on every
    chord window of the bar, is inadmissible too (A1, `planner.register_principal_clearance`, prelude_voices.md
    S10 S1.3: seat clearance is plan-hard, where the render used to re-octave the seat after the fact); a pedal
    span seats no runner against its walk and keeps the apex row alone.

    The walk is the span's planned texture's PRINCIPAL (`planner.texture_plan`, L021), asserted to be the rank
    roles' walk voice. A span whose principal the texture seats TACET (a D.solo's, S1.4 B3) is one voiceless
    `tacet_nodes` node per bar -- no candidate, no apex hook, no A1 hook -- so the script leaves its walk None
    there and `register_presence` holds it to the texture. The T decision is the texture's own one test of a solo
    span (`SpanTexture.runner_alone`: the principal is T), never the owner cause's."""
    roles = span_roles(spec=fg, layout=layout)
    assert fg.texture is not None and fg.texture.principal == roles.walk_voice, (
        f"span at bar {fg.start_bar}: " + ("no planned texture" if fg.texture is None else
                                           f"its texture's principal v{fg.texture.principal} is not its walk voice "
                                           f"v{roles.walk_voice}")
        + " -- the register plan scripts the texture's principal (prelude_voices.md S4.5), stamped by "
          "planner.texture_plan before the register plan (L021)")
    walk = fg.texture.principal
    if fg.texture.runner_alone:
        return tacet_nodes(fg=fg)
    walk_home = walk_home_centre(roles=roles)
    runners = (runner_roots(spec=fg, roles=roles, scoring=scoring, grid=grid, bar_length=bar_length)
               if fg.spun_cell is not None else None)
    out: list[DPSpan] = []
    for bar in range(fg.start_bar, fg.start_bar + fg.bars):
        slot = slot_at(grid=grid, onset=(bar - 1) * bar_length)
        root_degree = root_degree_in_frame(slot=slot, frame_key=fg.from_key)
        c, h, w = voice_candidates(voice=walk, home_centre=walk_home, reach=_DEFAULT_REACH,
                                   frame_key=fg.from_key, root_degree=root_degree, scoring=scoring)
        apex = _apex_hook(frame=frame, voice=walk, bar=bar, window=w)
        out.append(DPSpan(bars=(bar,), voices=(walk,), candidates={walk: c},
                          home_seat={walk: h}, window={walk: w},
                          admissible=apex if runners is None else compose_admissible(apex, principal_runner_hook(
                              spec=fg, roles=roles, scoring=scoring, bar=bar, grid=grid, bar_length=bar_length,
                              runners=runners))))
    return out


def tacet_nodes(*, fg: FigurationSpec) -> list[DPSpan]:
    """One VOICELESS node per bar of a span whose walk voice is tacet (prelude_voices.md S10 S1.4): one empty
    state at cost 0 that shares no voice with a neighbour, so no seam edge crosses it (the solver's tacet
    promise, register_script_solve's module docstring) and `assemble_script` leaves its bars None. A node, not
    a gap: deleting the bars would join the spans either side of a solo that is not the chain's tail. Stated
    once for `_figuration_bars` (since S1.4 B3) and the S1.4 dark reporter (`tools/nvoice_s1_4_plan.py`)."""
    return [DPSpan(bars=(bar,), voices=(), candidates={}, home_seat={}, window={})
            for bar in range(fg.start_bar, fg.start_bar + fg.bars)]


def _apex_hook(*, frame: RegisterFrame, voice: int, bar: int,
               window: Mapping[int, tuple[int, int]]) -> Callable[[Mapping[int, int]], tuple[str, ...]]:
    """The walk span's `admissible`: the apex-supremacy row a seat fails, by the frame's own rule."""
    return lambda seats: (
        (f"apex_supremacy v{voice} bar {bar}",)
        if frame.breaks_apex(voice=voice, bar=bar, hi=window[seats[voice]][1]) else ())


def _episode_span(*, episode: EpisodeSpec, frame: RegisterFrame, scoring: Scoring) -> DPSpan:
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


def _entry_span(*, entry: EntrySpec, pair: GeneratedSubjectPair, frame: RegisterFrame,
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


def build_dp_spans(*, frame: RegisterFrame, figurations: list[FigurationSpec],
                   entries: list[EntrySpec], episodes: list[EpisodeSpec],
                   grid: HarmonicGrid | None, scoring: Scoring, bar_length: Fraction,
                   pair: GeneratedSubjectPair | None = None) -> tuple[DPSpan, ...]:
    """The DP problem for the piece, ordered by first bar: figuration spans are tiled per BAR
    (S2), the imitative chain per span -- each entry carrying the PAIR at its lines' own reach
    (S4), each episode the whole texture at the authored default (S3's concern).

    `grid` is read on the figuration branch only (each bar's chord root) and may be None for an
    imitative chain, whose spans are tonic-anchored; `pair` is the imitative chain's material and
    is required there. Stating both as the branch requires is what lets the entry seat solve this
    chain BEFORE the harmonic grid exists -- the grid is built from the notes the seated entries
    sound, so a seat that waited for it could never be a seat input."""
    if figurations:
        assert grid is not None, "build_dp_spans: a figuration chain seats off the bar's chord root"
        layout = from_scoring(scoring=scoring)
        spans = [dps for fg in figurations
                 for dps in _figuration_bars(fg=fg, frame=frame, scoring=scoring, layout=layout,
                                              grid=grid, bar_length=bar_length)]
    else:
        assert pair is not None or not entries, (
            "build_dp_spans: an imitative chain needs the pair whose lines its entries sound "
            "-- without it the span would claim the authored default reach and the plan would "
            "hold one root octave per voice per key (entry_line_seats)")
        spans = [_entry_span(entry=e, pair=pair, frame=frame, scoring=scoring) for e in entries]
        spans += [_episode_span(episode=ep, frame=frame, scoring=scoring) for ep in episodes]
    return tuple(sorted(spans, key=lambda s: s.bars[0]))
