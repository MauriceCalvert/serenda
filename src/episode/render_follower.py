"""Follower preparation for the episode renderer.

The follower-knot preparation and the #0069 organum fallback (#0017/#0069):
the episode pair's second voice reacts to the pinned leader. Shared by the
repetition and free-tail renderers.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid
from counterpoint_solver import CounterpointSolver
from episode.episode_solver import (
    EpisodeKnot,
    ExistingVoiceGrid,
    SolverResult,
)
from episode.render_grids import _resample_to_grid
from episode.render_knots import (
    _build_knots,
    _decouple_locked_knots,
    _octave_shift_if_needed,
)
from episode.render_types import StartSeam
from episode.rhythm_transform import TransformedGrid
from episode.solver_types import SolverConfig
from tracer import NULL_TRACER, Tracer


def _prepare_follower(
    lower_deg_t: tuple[int, ...],
    lower_pls_t: tuple[int, ...],
    f_grid: TransformedGrid,
    leader_result: SolverResult,
    leader_grid: TransformedGrid,
    pl_low: int,
    pl_high: int,
    lower_opening: int,
    follower_is_above: bool,
    harmonic_grid: HarmonicGrid,
    key: str,
    metre: tuple[int, int],
    rep_onset: Fraction,
    bar_length: Fraction,
    start_seam: StartSeam | None = None,
    tracer: Tracer = NULL_TRACER,
) -> tuple[list[EpisodeKnot], tuple[int, ...], tuple[int, ...]]:
    """Follower knots plus the resampled leader for one repetition:
    build knots from the sliced skeleton, register-shift them, then
    decouple contour-locked knots (#0017), excluding first-knot
    candidates that complete a seam parallel when a start_seam is
    given (#0008). Shared by the main follower path and both
    soft-fallback paths -- the lock pathology is the same in all three
    (M005)."""
    f_knots: list[EpisodeKnot] = _build_knots(
        degrees=lower_deg_t, pitch_levels=lower_pls_t, grid=f_grid,
    )
    _, f_knots = _octave_shift_if_needed(
        pitch_levels=lower_pls_t, knots=f_knots,
        pl_low=pl_low, pl_high=pl_high,
    )
    resampled_degs, resampled_pls = _resample_to_grid(
        result=leader_result,
        source_grid=list(leader_grid.positions),
        target_grid=list(f_grid.positions),
    )
    f_knots = _decouple_locked_knots(
        f_knots=f_knots, f_grid=f_grid, leader_pls=resampled_pls,
        leader_degrees=resampled_degs,
        lower_opening=lower_opening, pl_low=pl_low, pl_high=pl_high,
        follower_is_above=follower_is_above,
        harmonic_grid=harmonic_grid, frame_key=key, metre=metre,
        rep_onset=rep_onset, bar_length=bar_length,
        start_seam=start_seam, tracer=tracer,
    )
    return f_knots, resampled_degs, resampled_pls


def _organum_follower(
    f_grid: TransformedGrid,
    f_knots: list[EpisodeKnot],
    resampled_degs: tuple[int, ...],
    resampled_pls: tuple[int, ...],
    leader_opening: int,
    leader_is_above: bool,
    lower_opening: int,
    pl_low: int,
    pl_high: int,
    f_chord: list[frozenset[int]] | None,
    f_fig: list[int | None],
    metre: tuple[int, int],
    mode: str,
    phrase_start: float,
    phrase_end: float,
    solver: CounterpointSolver,
    config: SolverConfig,
) -> SolverResult | None:
    """#0069 guaranteed-feasible fallback for an episode-infeasible subject.

    When no transform pair admits a clean JOINT solve against the pinned
    leader -- the D013/R015 hard blocks stay infeasible even at a
    full-octave follower window -- solve the follower SOLO with the leader
    as a soft-cost-only existing voice (hard_constraints=False, the v1.3
    leader-aware organum mode). Pairwise perfect/dissonance blocks then
    cannot fail the solve, so a realisation always exists; any residual
    parallel is left for the checker to flag rather than aborting the whole
    compose (D015: log + continue, never abort on a feasibility fault; D008:
    handled in the layer that owns episode realisation). Deterministic
    (A005): same inputs, same path. The follower's knots stay hard anchors,
    so the opening/seam contracts the caller already wrote into f_knots are
    honoured."""
    return solver.solve_voice(
        config=config,
        rhythm_grid=list(f_grid.positions),
        knots=f_knots,
        existing_voice=ExistingVoiceGrid(
            degrees=resampled_degs,
            pitch_levels=resampled_pls,
            opening_degree=leader_opening,
            is_above=leader_is_above,
        ),
        pl_low=pl_low, pl_high=pl_high,
        opening_degree=lower_opening,
        metre=metre, mode=mode,
        chord_tones_per_beat=f_chord,
        figure_targets=f_fig,
        phrase_position_start=phrase_start,
        phrase_position_end=phrase_end,
        hard_constraints=False,
    )
