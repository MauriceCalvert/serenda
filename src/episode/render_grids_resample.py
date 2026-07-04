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


def _resample_pre_attack_pls(
    result: SolverResult,
    source_grid: list[tuple[Fraction, Fraction]],
    target_grid: list[tuple[Fraction, Fraction]],
) -> tuple[int, ...]:
    """For each target onset, the source pitch level at the latest source
    ATTACK STRICTLY BEFORE it -- the leader's vertical at the common offset
    just before this voice attacks. Differs from _resample_to_grid (which
    takes the note sounding AT the onset) only when a source attack lands
    between two target onsets; then it captures that intervening leader
    move so the parallel check sees it (#0023 realised-parallel leak). At
    the first target onset there is no earlier attack, so it returns the
    opening value (unused: the solver evaluates transitions from t>=1)."""
    pre_pls: list[int] = []
    for t_onset, _ in target_grid:
        idx: int = 0
        for i, (s_onset, _) in enumerate(source_grid):
            if s_onset < t_onset:
                idx = i
            else:
                break
        pre_pls.append(result.pitch_levels[idx])
    return tuple(pre_pls)
