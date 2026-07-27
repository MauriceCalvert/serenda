"""Leader->follower grid resampling.

Split from render_grids.py (M008 size): the two leaf helpers that read a solver
result off its source grid onto the target grid positions -- the note sounding at
each onset, and the leader's vertical at the latest attack strictly before it.
Re-exported from episode.render_grids so external callers resolve the original
module path unchanged.
"""
from __future__ import annotations

from fractions import Fraction

from episode.episode_solver import SolverResult


def _resample_to_grid(
    result: SolverResult,
    source_grid: list[tuple[Fraction, Fraction]],
    target_grid: list[tuple[Fraction, Fraction]],
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Resample solver result from source grid onto target grid positions.

    For each target onset, finds the source note sounding at that moment.
    """
    target_degrees: list[int] = []
    target_pls: list[int] = []

    for t_onset, _ in target_grid:
        # Find last source position whose onset <= t_onset
        idx: int = 0
        for i, (s_onset, _) in enumerate(source_grid):
            if s_onset <= t_onset:
                idx = i
            else:
                break
        target_degrees.append(result.degrees[idx])
        target_pls.append(result.pitch_levels[idx])

    return tuple(target_degrees), tuple(target_pls)
