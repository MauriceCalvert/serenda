"""Render an EpisodeSpec to Notes via solver-based voice generation.

For each repetition: transpose skeleton, apply rhythm transform, call
episode_solver for leader then follower.  See
docs/Tier4_Specs/episode_renderer_v2.md.

This module is the FACADE for the episode renderer. The realisation logic
lives in cohesive `render_*` sibling modules (grids, knots, seams, middle,
the rep / free-tail phases, the emit / finalise phase, the window escalation);
this file keeps only the public entry point `render_episode`, and re-exports the
public surface plus the `_`-prefixed names the white-box tests reach by name.
The split is a pure symbol move -- siblings import from the render_* modules,
never from one another, so the import graph stays a DAG.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    Note,
    Scoring,
)
from checker.pair_scope import episode_scope
from counterpoint.entry_seam_law import StampOpening
from counterpoint_solver import CounterpointSolver, DEFAULT_COUNTERPOINT_SOLVER
from episode.episode_solver import load_solver_config
from episode.solver_types import SolverConfig

from episode.episode_planner import _statement_span
from episode.rhythm_transform import load_transforms
# Re-exported on the facade so `from episode.episode_renderer import X`
# resolves for every importer and white-box test, exactly as before the split.
from episode.render_grids import (  # noqa: F401
    _extend_grid,
    _tiled_tail_grid,
)
from episode.render_knots import (  # noqa: F401
    _decouple_locked_knots,
    _slot_root_third_degrees,
    _uncrossed_span_knots,
)
from episode.render_seams import (  # noqa: F401
    _seam_safe_final_pl,
)
from episode.render_repetition import _render_repetition
from episode.render_certified_seams import closing_vertical
from episode.render_certified_context import result_notes
from episode.render_free_tail import _render_free_tail
# _degrees_to_notes re-exported so the documented emit-path name still resolves
# from this module path (`from episode.episode_renderer import _degrees_to_notes`).
from episode.render_finalise import _finalise_notes, episode_texture_faults
from episode.render_finalise import _degrees_to_notes  # noqa: F401
from episode.render_raw_lines import episode_raw_lines
from episode.render_types import (
    EpisodeCascade,
    RepetitionResult,
    StartSeam,  # noqa: F401
    _EpisodeContext,
    _RepetitionOutput,
)
from theory.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    parse_key,
)
from tracer import NULL_TRACER, Tracer

# Public surface of this module: the episode renderer entry point. Every other
# name is a private implementation detail (`_`-prefixed); the white-box tests
# that reach into them import by explicit name, which `__all__` does not gate.
__all__ = [
    "cascade_episode",
    "finalise_episode",
    "render_episode",
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def _build_episode_context(
    *,
    spec: EpisodeSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: dict[int, int] | None,
    next_seam: dict[int, int] | None,
    arrival: dict[int, int],
    departure: dict[int, int],
    entry_seam: dict[int, StampOpening],
    neighbours: tuple[Note, ...],
    solver: CounterpointSolver,
) -> _EpisodeContext:
    """The episode-invariant context every repetition and the free tail read (M002): the
    keys/scale, transforms, the once-loaded SolverConfig, statement span, exchange point, the
    scoring's formation (which orients the spec's planned pair) and the crossing gates' pair
    input, bundled once so the phase bodies take a single frozen argument. Extracted
    from `render_episode` (M008); a pure value transform of its former preamble."""
    assert scoring.formation is not None, (
        f"episode at bar {spec.start_bar}: the render orients its planned pair (lead {spec.lead_voice}, follower "
        f"{spec.follower_voice}) by the scoring's FORMATION, and this scoring carries none; score it with "
        f"driver_scoring.scoring_from_formation (a test: tests/formed_scoring.formed)")
    # The episode is ENTERED at its bar plus whatever a preceding delayed entry still sounds
    # into it (#0500); its END is unchanged, because it still owns its bars. So a
    # start_offset shortens the episode rather than displacing it.
    episode_onset: Fraction = (spec.start_bar - 1) * bar_length + spec.start_offset
    key: str = spec.from_key
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    # Load the SolverConfig ONCE and thread it (via ctx) to every solve, so no site lazy-loads
    # solver_config.yaml. The figure-selection cadence zone matches the solver's own.
    config: SolverConfig = load_solver_config()
    # The planned pair carries the skeleton's two lines (its lead and follower, oriented by the
    # formation); exchange_at defaults to the rep count (no rep reaches it) when the episode has
    # no viable voice exchange.
    return _EpisodeContext(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, prev_seam=prev_seam, next_seam=next_seam,
        arrival=arrival, departure=departure, entry_seam=entry_seam, neighbours=neighbours,
        key=key, root_pc=root_pc, mode=mode, scale=scale,
        transforms=load_transforms(), cadence_onset=config.cadence_onset,
        statement_span=_statement_span(skeleton=spec.skeleton, metre=metre),
        exchange_at=spec.exchange_at if spec.exchange_at is not None else spec.repetition_count,
        episode_onset=episode_onset,
        episode_end=(spec.start_bar - 1) * bar_length + spec.bars * bar_length,
        pairs=episode_scope(scoring.formation),
        solver=solver, config=config,
    )


def cascade_episode(
    spec: EpisodeSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: dict[int, int] | None = None,
    next_seam: dict[int, int] | None = None,
    arrival: dict[int, int] | None = None,
    departure: dict[int, int] | None = None,
    entry_seam: dict[int, StampOpening] | None = None,
    neighbours: tuple[Note, ...] = (),
    solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
    tracer: Tracer = NULL_TRACER,
) -> EpisodeCascade:
    """Realise an episode up to its finalisation: the context, every rep (the rep loop), the free tail
    (M3a, output/nvoice_parts/m3/design.md S3.4). `finalise_episode` emits it; `render_episode` is the two.
    G's running state (the previous close, the prior notes, the previous exchange signature, the figure
    history) stays local here, as it always was.

    Mode is derived from spec.from_key (#0013): a journey area whose
    mode differs from the home key (vi in major, III in minor) must
    render in ITS OWN scale, not the brief's.

    prev_seam / next_seam (#0008 seam contract, voice-indexed MIDI):
    the adjacent spans' verticals at the common offsets nearest the
    episode's boundaries. The plan-time stage (`planner.episode_cascades`)
    renders every stamp first and threads them here; the episode then refuses start- and end-side
    pitch choices that would complete a D013 parallel across the seam
    (start: the #0017 first-knot re-derivation; end: the free-tail
    targets, the last leader tail knot over a pedal, and the last
    follower knot). None disables the corresponding veto.

    entry_seam (fingerprints W1 S4.7c): each voice's opening in the next stamp -- its first two
    sounded pitches and their key -- that the entry-seam law judges the last repetition's move
    into when that repetition abuts the stamp (`counterpoint.entry_seam_law`). Empty when no stamp
    abuts the episode (the bare test call): the law then has nothing to judge.

    neighbours (plan_execute.md S7.4.1 (B)/(D)): the sounding notes within a bar either side
    (`driver_pipeline.seam_neighbours`). The first repetition must settle a struck 2nd the stamp
    before leaves open, and a repetition abutting the next stamp must not strike one its opening
    leaves untreated (`episode.render_seam_clash`). Empty (the bare test call): nothing to judge.

    arrival / departure (bar23_register, voice-indexed MIDI): each voice's own
    last pitch before the episode and first pitch in the next stamp -- the
    endpoints the chord-outlining carrier's register band travels between
    (`render_carrier_frame.register_frame`). A voice absent from both
    (no adjacent material in that voice; the bare test call) takes its planned
    register centre.

    The free tail's span [tail_onset, episode_end) rides the cascade (finding 0314): the checker makes the
    chordal THIRD omissible over it, since a directed 2-voice transition implies rather than states its
    harmony (corpus: Bach omits the third ~11-18% of 2-voice windows, the root 0%).
    """
    ctx: _EpisodeContext = _build_episode_context(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, prev_seam=prev_seam, next_seam=next_seam,
        arrival=arrival if arrival is not None else {},
        departure=departure if departure is not None else {},
        entry_seam=entry_seam if entry_seam is not None else {},
        neighbours=neighbours,
        solver=solver,
    )
    cumulative_offset: Fraction = Fraction(0)
    results: list[RepetitionResult] = []
    leader_voices: list[int] = []
    # Per-voice figure selections across the whole episode (M5b): the
    # Rule of Three reads this so no figure sequences more than twice.
    figure_history: dict[int, list[str]] = {}

    prev_close: dict[int, int] | None = ctx.prev_seam
    # The previous exchange rep's content signature (design S16.1): a densely-fragmented
    # bar can seat several exchange sub-reps of the SAME transposed fragment, a cross-rep
    # literal_repeat the isolated certifier cannot see. Threaded so the next exchange rep
    # refuses a seat IDENTICAL to this one; a joint-solve rep resets it to None.
    prev_exchange_sig: tuple | None = None
    # Every rep realised so far, at absolute onsets (design S18b): the certified selection judges
    # each candidate against this accumulating context, so it never introduces a cross-rep
    # masked_resolution (a leap-resolution undercut across the seam) or literal_repeat (a support
    # cell looped across a dense non-modulating bar) -- the two hard faults the isolated seat gate
    # is blind to. Joint-solve and prep reps contribute too, so a certified rep sees them.
    prior_notes: list[Note] = []
    for r in range(spec.repetition_count):
        rep_out: _RepetitionOutput = _render_repetition(
            ctx=ctx, r=r, cumulative_offset=cumulative_offset,
            figure_history=figure_history, tracer=tracer, prev_close=prev_close,
            prev_exchange_sig=prev_exchange_sig, prior_notes=prior_notes,
        )
        results.append(rep_out.result)
        leader_voices.append(rep_out.leader_voice)
        cumulative_offset += rep_out.advance
        prev_exchange_sig = rep_out.exchange_sig
        prior_notes = prior_notes + result_notes(
            result=rep_out.result, leader_voice=rep_out.leader_voice, ctx=ctx,
        )
        # The closing vertical the NEXT rep's certified-exchange seam veto reads
        # (D3, S15 step 2): the exchange changes the follower's seam pitches, so the
        # forward boundary alone cannot see the previous close.
        prev_close = closing_vertical(
            result=rep_out.result, leader_voice=rep_out.leader_voice, ctx=ctx,
        )

    # 13. Free tail (directed voice-leading toward the target register):
    #     extracted to _render_free_tail; None when there is no tail to render.
    tail_out: RepetitionResult | None = _render_free_tail(
        ctx=ctx, cumulative_offset=cumulative_offset,
        results=results, leader_voices=leader_voices,
        figure_history=figure_history, tracer=tracer,
    )
    tail_span: tuple[Fraction, Fraction] | None = None
    if tail_out is not None:
        results.append(tail_out)
        leader_voices.append(leader_voices[-1])
        tail_span = (tail_out.onset_offset, ctx.episode_end)
    _trace_priced(ctx=ctx, results=results, leader_voices=leader_voices, tracer=tracer)
    return EpisodeCascade(ctx=ctx, results=tuple(results), leader_voices=tuple(leader_voices), tail_span=tail_span)


def _trace_priced(
    *, ctx: _EpisodeContext, results: list[RepetitionResult], leader_voices: list[int], tracer: Tracer,
) -> None:
    """REPORT the texture faults the episode's searches priced instead of refusing (operator ruling 2026-10-07;
    `render_finalise.episode_texture_faults`): one trace line each. Diagnostic only, nothing reads it back."""
    raw = episode_raw_lines(results=results, spec=ctx.spec, key=ctx.key, episode_end=ctx.episode_end,
                            leader_voices=leader_voices)
    for fault in episode_texture_faults(raw=raw, metre=ctx.metre, scoring=ctx.scoring):
        tracer.trace_decision(
            f"L2e Episode bar {int(fault.onset / ctx.bar_length) + 1}: priced {fault.kind} (a checker warning the "
            f"search paid for, never refused): {fault.detail}")


def finalise_episode(*, cascade: EpisodeCascade) -> list[Note]:
    """Emit a realised episode: the grid spelling and the R016 truncation, the held pedals, the tied suspensions,
    the Device D burst (`render_finalise._finalise_notes`), then the episode's key on every note. Every input but
    the reps comes from the cascade's context, so the episode window is stated once.

    Asserts: R016 -- no note extends beyond the episode's end boundary."""
    ctx: _EpisodeContext = cascade.ctx
    notes: list[Note] = _finalise_notes(
        results=list(cascade.results), spec=ctx.spec, key=ctx.key,
        episode_end=ctx.episode_end, leader_voices=list(cascade.leader_voices),
        harmonic_grid=ctx.harmonic_grid, metre=ctx.metre, scoring=ctx.scoring,
    )
    # The whole episode renders in its own key (key == spec.from_key; the sequence
    # transposes WITHIN that key's scale, so every note's degree is in it) -- stamp it so
    # the speller reads the frame off the note, never re-deriving it from the grid, which
    # need not have recorded this area's tonicisation (finding 0179 -- the crash path).
    return [replace(n, local_key=ctx.key) for n in notes]


def render_episode(
    spec: EpisodeSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: dict[int, int] | None = None,
    next_seam: dict[int, int] | None = None,
    arrival: dict[int, int] | None = None,
    departure: dict[int, int] | None = None,
    entry_seam: dict[int, StampOpening] | None = None,
    neighbours: tuple[Note, ...] = (),
    solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
    tracer: Tracer = NULL_TRACER,
    tail_span_out: list[tuple[Fraction, Fraction]] | None = None,
) -> list[Note]:
    """Render a complete episode to Note objects: `finalise_episode(cascade_episode(...))`, kept for the
    callers that render one episode whole (the tests). Notes for both voices, absolute onsets, sorted by
    onset then voice. The free tail's span, when there is one, is appended to *tail_span_out*.

    Asserts: R016 -- no note extends beyond the episode's end boundary."""
    cascade: EpisodeCascade = cascade_episode(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
        prev_seam=prev_seam, next_seam=next_seam, arrival=arrival, departure=departure,
        entry_seam=entry_seam, neighbours=neighbours, solver=solver, tracer=tracer,
    )
    if tail_span_out is not None and cascade.tail_span is not None:
        tail_span_out.append(cascade.tail_span)
    return finalise_episode(cascade=cascade)
