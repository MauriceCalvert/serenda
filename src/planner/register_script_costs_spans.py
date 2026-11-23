"""The register DP's SPAN CHAIN (register_authority_specs.md S4.4): the figuration walk's per-bar nodes, the tacet
node, and the chain assembler `build_dp_spans` -- split out of `planner.register_script_costs` (M008; A3b critique
2's n5), which keeps the candidate core (`DPSpan`, `voice_candidates`, the home and window rules) and the imitative
span builders.

Figuration spans yield ONE DPSpan PER BAR (S2, S13.7) -- candidates from the bar's own chord root -- and a TACET walk
one voiceless node per bar (`tacet_nodes`, S1.4 B3). A CO-RUN turn (A3b, output/nvoice_parts/a3b/design.md S3.3)
claims its head's reach and is then PINNED to the seat path the register's co-run turn plan chooses
(`planner.register_corun_turns.pin_corun_turns`): its directed home and its turn prices; the solved surface's seams
are fill 2's turn veto (A3b.3). (KB3.8a.2's JOINT secondary nodes went with KB3's dark code, deleted 2026-10-07:
no span seats a secondary.) The chain is ordered by bar.
"""
from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_PEDAL
from common.domain import (EntrySpec, EpisodeSpec, FigurationSpec, GeneratedSubjectPair,
                           HarmonicGrid, Scoring)
from common.domain_register import RegisterFrame
from planner.register_corun_turns import corun_reach_of, pin_corun_turns
from planner.register_principal_clearance import compose_admissible, principal_runner_hook, runner_roots
from planner.register_script_costs import (DPSpan, apex_hook, entry_span, episode_span, seat_windows,
                                           voice_candidates, walk_home_centre)
from planner.register_spun_support_seats import spun_support_bar
from register.skeleton import root_degree_in_frame
from register.span_frame import texture_of
from theory.grid_harmony import slot_at

# The reach a FIGURATION span's walk voice claims. Both imitative span kinds read their own
# bound now -- the entry its line's extent, the episode the band its renderers seat into -- so
# this authored default no longer stands in for a line anywhere.
_DEFAULT_REACH: tuple[int, int] = (2, 2)   # moderate melodic ambitus for a non-figuration voice


def figuration_bars(*, fg: FigurationSpec, frame: RegisterFrame, scoring: Scoring,
                     grid: HarmonicGrid, bar_length: Fraction) -> list[DPSpan]:
    """One DPSpan PER BAR for the WALK voice ONLY (S2 S13.7): the figure keeps its trajectory, so
    only the walk/support voice is scripted. Placing ONLY the walk is load-bearing -- the DP's
    continuity edge couples consecutive bars that share the walk's voice INDEX, so WITHIN a
    carrier-tenure the walk is continuous (the owed-ears seam fix) and AT a carrier swap the walk
    changes index, the edge DROPS, and the incoming walk seats at its own ear-tuned home (the
    deliberate swap register event, clear of the migrated figure). Placing the unused figure thread
    too would edge-couple its seat into the walk's and drag the bass-led walk off its home. (The runner stays
    unplaced at every N.) Each
    bar's candidates come from ITS OWN chord root (render seats a zero-distance winner); the walk is
    anchored at its EAR-TUNED home -- `walk_target` + the bass-led lift, the known-clear register
    (operator ruling 2026-08-27: the frame's per-voice home is the FIGURE home and sits the bass-led
    walk too low to clear the figure). A seat whose window passes the frame's apex is INADMISSIBLE where it is
    chosen (`apex_hook`, S1.0 C29): the ladder's rung 1, which trimmed every bar's top seat when one bar
    broke the apex, never has to. On a SPUN span a seat that does not clear its runner by the ruled gap, on every
    chord window of the bar, is inadmissible too (A1, `planner.register_principal_clearance`, prelude_voices.md
    S10 S1.3: seat clearance is plan-hard, where the render used to re-octave the seat after the fact); a pedal
    span seats no runner against its walk and keeps the apex row alone.

    The walk is the span's planned texture's PRINCIPAL (`planner.texture_plan`, L021), read with its runner
    off the texture (`span_frame.texture_of`). A span whose principal the texture seats TACET (a D.solo's, S1.4 B3) is one voiceless
    `tacet_nodes` node per bar -- no candidate, no apex hook, no A1 hook -- so the script leaves its walk None
    there and `register_presence` holds it to the texture. The T decision is the texture's own one test of a solo
    span (`SpanTexture.runner_alone`: the principal is T), never the owner cause's."""
    texture = texture_of(spec=fg)
    walk = texture.principal
    if texture.runner_alone:
        return tacet_nodes(fg=fg)
    if fg.figure_family == FIGURE_FAMILY_PEDAL and fg.pedal_notes:
        return pedal_nodes(spec=fg, frame=frame, bar_length=bar_length)
    walk_home = walk_home_centre(spec=fg)
    runners = (runner_roots(spec=fg, grid=grid, bar_length=bar_length)
               if fg.spun_cell is not None else None)
    out: list[DPSpan] = []
    reach = corun_reach_of(spec=fg)
    for bar in range(fg.start_bar, fg.start_bar + fg.bars):
        if runners is not None and reach is None:
            out.append(spun_support_bar(spec=fg, frame=frame, scoring=scoring, grid=grid, bar_length=bar_length,
                                        bar=bar, runners=runners, reach=_DEFAULT_REACH, home=walk_home))
            continue
        slot = slot_at(grid=grid, onset=(bar - 1) * bar_length)
        root_degree = root_degree_in_frame(slot=slot, frame_key=fg.from_key)
        c, h, w = voice_candidates(voice=walk, home_centre=walk_home, reach=_DEFAULT_REACH,
                                   frame_key=fg.from_key, root_degree=root_degree, scoring=scoring)
        if reach is not None:   # a co-run: its windows claim the union of its derivations' reaches (A3b S3.3)
            w = seat_windows(candidates=c, reach=reach, inst=scoring.assignments[walk])
        apex = apex_hook(frame=frame, voice=walk, bar=bar, window=w)
        out.append(DPSpan(bars=(bar,), voices=(walk,), candidates={walk: c},
                          home_seat={walk: h}, window={walk: w},
                          admissible=apex if runners is None else compose_admissible(apex, principal_runner_hook(
                              spec=fg, scoring=scoring, bar=bar, grid=grid, bar_length=bar_length,
                              runners=runners))))
    return out


def pedal_nodes(*, spec: FigurationSpec, frame: RegisterFrame, bar_length: Fraction) -> list[DPSpan]:
    """Pin the holder's sounded pitches instead of reserving an unsounded chord-root excursion."""
    walk = texture_of(spec=spec).principal
    pitches_by_bar: dict[int, list[int]] = {}
    for note in spec.pedal_notes:
        if note.voice == walk:
            pitches_by_bar.setdefault(int(note.onset // bar_length) + 1, []).append(note.pitch)
    spans: list[DPSpan] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        pitches = pitches_by_bar.get(bar)
        assert pitches, f"Pedal plan has no sounded holder pitch in bar {bar} for part {walk}."
        first = pitches[0]
        windows = {first: (min(pitches), max(pitches))}
        spans.append(DPSpan(bars=(bar,), voices=(walk,), candidates={walk: (first,)},
                            home_seat={walk: first}, window={walk: windows},
                            admissible=apex_hook(frame=frame, voice=walk, bar=bar, window=windows)))
    return spans


def tacet_nodes(*, fg: FigurationSpec) -> list[DPSpan]:
    """One VOICELESS node per bar of a span whose walk voice is tacet (prelude_voices.md S10 S1.4): one empty
    state at cost 0 that shares no voice with a neighbour, so no seam edge crosses it (the solver's tacet
    promise, register_script_solve's module docstring) and `assemble_script` leaves its bars None. A node, not
    a gap: deleting the bars would join the spans either side of a solo that is not the chain's tail. Stated
    once for `figuration_bars` (since S1.4 B3) and the S1.4 dark reporter (`tools/nvoice_s1_4_plan.py`)."""
    return [DPSpan(bars=(bar,), voices=(), candidates={}, home_seat={}, window={})
            for bar in range(fg.start_bar, fg.start_bar + fg.bars)]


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
        spans = [dps for fg in figurations
                 for dps in figuration_bars(fg=fg, frame=frame, scoring=scoring,
                                              grid=grid, bar_length=bar_length)]
        spans = pin_corun_turns(spans=spans, figurations=figurations)
    else:
        assert pair is not None or not entries, (
            "build_dp_spans: an imitative chain needs the pair whose lines its entries sound "
            "-- without it the span would claim the authored default reach and the plan would "
            "hold one root octave per voice per key (entry_line_seats)")
        spans = [entry_span(entry=e, pair=pair, frame=frame, scoring=scoring) for e in entries]
        spans += [episode_span(episode=ep, frame=frame, scoring=scoring) for ep in episodes]
    return tuple(sorted(spans, key=lambda s: s.bars[0]))
