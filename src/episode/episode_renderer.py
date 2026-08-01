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
from common import voice_layout
from common.voice_layout import VoiceLayout
from counterpoint_solver import CounterpointSolver, DEFAULT_COUNTERPOINT_SOLVER
from episode.episode_solver import load_solver_config
from episode.solver_types import SolverConfig

from episode.episode_planner import _statement_span
from episode.rhythm_transform import (
    TransformSpec,
    load_transforms,
)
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
    _end_seam_follower_knots,
    _seam_safe_final_pl,
)
from episode.render_repetition import _render_repetition
from episode.render_free_tail import _render_free_tail
from episode.render_rep_reseat import reseat_rep_seams
# _degrees_to_notes re-exported so the documented emit-path name still resolves
# from this module path (`from episode.episode_renderer import _degrees_to_notes`).
from episode.render_finalise import _finalise_notes
from episode.render_finalise import _degrees_to_notes  # noqa: F401
from episode.render_types import (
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
    "render_episode",
]


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def render_episode(
    spec: EpisodeSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    prev_seam: dict[int, int] | None = None,
    next_seam: dict[int, int] | None = None,
    solver: CounterpointSolver = DEFAULT_COUNTERPOINT_SOLVER,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render a complete episode to Note objects.

    Returns notes for both voices with absolute onsets, MIDI pitches,
    and voice indices.  Notes are sorted by onset then voice.

    Mode is derived from spec.from_key (#0013): a journey area whose
    mode differs from the home key (vi in major, III in minor) must
    render in ITS OWN scale, not the brief's.

    prev_seam / next_seam (#0008 seam contract, voice-indexed MIDI):
    the adjacent spans' verticals at the common offsets nearest the
    episode's boundaries. The driver renders every stamp first and
    threads them here; the episode then refuses start- and end-side
    pitch choices that would complete a D013 parallel across the seam
    (start: the #0017 first-knot re-derivation; end: the free-tail
    targets, the last leader tail knot over a pedal, and the last
    follower knot). None disables the corresponding veto.

    Asserts: R016 -- no note extends beyond the episode's end boundary.
    """
    episode_onset: Fraction = (spec.start_bar - 1) * bar_length
    episode_end: Fraction = episode_onset + spec.bars * bar_length
    key: str = spec.from_key
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = (
        MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    )

    transforms: list[TransformSpec] = load_transforms()
    # The figure-selection cadence zone matches the solver's own
    # (cadential_safe gates where the solver opens its cadence pull). Load the
    # SolverConfig ONCE here and thread it (via ctx) to every solve, so no site
    # lazy-loads solver_config.yaml -- byte-identical (same YAML) to the former
    # per-call `load_solver_config()`.
    config: SolverConfig = load_solver_config()
    cadence_onset: float = config.cadence_onset

    statement_span: Fraction = _statement_span(skeleton=spec.skeleton, metre=metre)

    exchange_at: int = spec.exchange_at if spec.exchange_at is not None else spec.repetition_count

    # The structural pair: the two outer voices carry the skeleton's two
    # lines. For the two-voice genres these are {0, 1}. Resolved ONCE, from the
    # canonical register layout, and threaded on the context (#0156).
    layout: VoiceLayout = voice_layout.from_scoring(scoring=scoring)

    cumulative_offset: Fraction = Fraction(0)
    results: list[RepetitionResult] = []
    leader_voices: list[int] = []
    # Per-voice figure selections across the whole episode (M5b): the
    # Rule of Three reads this so no figure sequences more than twice.
    figure_history: dict[int, list[str]] = {}

    # The episode-invariant context every repetition and the free tail read
    # (M002): bundled once so the rep/tail bodies take it as a single frozen
    # argument instead of a dozen loose parameters.
    ctx: _EpisodeContext = _EpisodeContext(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre,
        harmonic_grid=harmonic_grid, prev_seam=prev_seam, next_seam=next_seam,
        key=key, root_pc=root_pc, mode=mode, scale=scale,
        transforms=transforms, cadence_onset=cadence_onset,
        statement_span=statement_span, exchange_at=exchange_at,
        episode_onset=episode_onset, episode_end=episode_end,
        layout=layout,
        solver=solver, config=config,
    )

    for r in range(spec.repetition_count):
        rep_out: _RepetitionOutput = _render_repetition(
            ctx=ctx, r=r, cumulative_offset=cumulative_offset,
            figure_history=figure_history, tracer=tracer,
        )
        results.append(rep_out.result)
        leader_voices.append(rep_out.leader_voice)
        cumulative_offset += rep_out.advance

    # 13. Free tail (directed voice-leading toward the target register):
    #     extracted to _render_free_tail; None when there is no tail to render.
    tail_out: RepetitionResult | None = _render_free_tail(
        ctx=ctx, cumulative_offset=cumulative_offset,
        results=results, leader_voices=leader_voices,
        figure_history=figure_history, tracer=tracer,
    )
    if tail_out is not None:
        results.append(tail_out)
        leader_voices.append(leader_voices[-1])

    # Register continuity across the repetition seams (#0159): a voice that
    # alternates leader (high) and uncross-shifted follower (low) via the
    # voice-exchange can jump past its actuator's physical leap ceiling at a rep
    # boundary. Shift the whole later rep-line by octaves to close any such seam
    # -- breach-only, so a clean episode is byte-identical.
    results = reseat_rep_seams(
        results=results, leader_voices=leader_voices, ctx=ctx,
    )

    # 14-17. Emit (grid spelling + R016 truncation), tie suspensions, and
    #     assert the R016 end boundary -- extracted to _finalise_notes.
    notes: list[Note] = _finalise_notes(
        results=results, spec=spec, key=key,
        episode_end=episode_end, leader_voices=leader_voices,
        harmonic_grid=harmonic_grid, scoring=scoring, metre=metre,
    )
    # The whole episode renders in its own key (key == spec.from_key; the sequence
    # transposes WITHIN that key's scale, so every note's degree is in it) -- stamp it so
    # the speller reads the frame off the note, never re-deriving it from the grid, which
    # need not have recorded this area's tonicisation (finding 0179 -- the crash path).
    return [replace(n, local_key=key) for n in notes]
