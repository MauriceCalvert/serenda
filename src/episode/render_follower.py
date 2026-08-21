"""Follower preparation for the episode renderer.

The follower-knot preparation (#0017): the episode pair's second voice reacts to
the pinned leader. Shared by the repetition and free-tail renderers. The former
#0069 organum fallback (a follower solved with the hard constraints off) is
DELETED -- a rep that cannot be realised cleanly is rejected, not organum-
substituted (L030, no degrade-and-continue).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicGrid
from episode.episode_solver import (
    EpisodeKnot,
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
    given (#0008). Shared by the repetition and free-tail follower
    paths -- the lock pathology is the same in both (M005)."""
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
