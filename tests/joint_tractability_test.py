"""Falsifiable checks for the joint-K tractability measurement.

Each check ships a fixture the measurement MUST handle a specific way; a veto
or reachability bug breaks at least one of them.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from episode.episode_solver import EpisodeKnot, PairVoiceInput, load_solver_config
from episode.joint_tractability import measure_joint_k

_METRE: tuple[int, int] = (4, 4)


def _grid() -> list[tuple[Fraction, Fraction]]:
    """Four quarter-note positions across one 4/4 bar."""
    return [(Fraction(i, 4), Fraction(1, 4)) for i in range(4)]


def _all_knot_voice(base_pos: int, pls: list[int], opening_degree: int) -> PairVoiceInput:
    """A voice pinned at every grid position (every column a knot)."""
    grid = _grid()
    knots = [
        EpisodeKnot(onset=grid[i][0], degree=opening_degree, pitch_level=pls[i])
        for i in range(4)
    ]
    return PairVoiceInput(
        rhythm_grid=grid, knots=knots,
        pl_low=min(pls), pl_high=max(pls),
        opening_degree=opening_degree, is_above=base_pos >= 0, base_pos=base_pos,
    )


def _seed_end_voice(
    base_pos: int, low: int, high: int, opening_degree: int, is_above: bool,
) -> PairVoiceInput:
    """First and last positions pinned (seed + cadence), interior free — so the
    two middle columns range the whole register."""
    grid = _grid()
    knots = [
        EpisodeKnot(onset=grid[0][0], degree=opening_degree, pitch_level=0),
        EpisodeKnot(onset=grid[3][0], degree=opening_degree, pitch_level=0),
    ]
    return PairVoiceInput(
        rhythm_grid=grid, knots=knots, pl_low=low, pl_high=high,
        opening_degree=opening_degree, is_above=is_above, base_pos=base_pos,
    )


def check_all_knots_collapse_to_one_state() -> None:
    """Every column fully pinned ⇒ exactly one reachable state per column.
    Rejects a model that invents states at knots."""
    a = _all_knot_voice(base_pos=0, pls=[0, 1, 2, 1], opening_degree=1)
    b = _all_knot_voice(base_pos=-4, pls=[0, -1, 0, -1], opening_degree=1)
    stat = measure_joint_k([a, b], metre=_METRE)
    assert stat.feasible, "fully-pinned problem must be feasible"
    assert all(c.unpruned_states == 1 for c in stat.columns), (
        f"all-knot columns must collapse to 1 state; got "
        f"{[c.unpruned_states for c in stat.columns]}"
    )


def check_adding_a_voice_grows_the_state_count() -> None:
    """A free interior column reaches strictly more joint states at K=3 than at
    K=2 on the same outer pair. Rejects a model where the third voice is inert."""
    upper = _seed_end_voice(base_pos=2, low=-3, high=3, opening_degree=1, is_above=True)
    lower = _seed_end_voice(base_pos=-6, low=-3, high=3, opening_degree=1, is_above=False)
    mid = _seed_end_voice(base_pos=-2, low=-3, high=3, opening_degree=1, is_above=True)
    s2 = measure_joint_k([upper, lower], metre=_METRE)
    s3 = measure_joint_k([upper, mid, lower], metre=_METRE)
    assert s3.max_unpruned > s2.max_unpruned, (
        f"K=3 must reach more states than K=2; got {s3.max_unpruned} vs "
        f"{s2.max_unpruned}"
    )


def check_impossible_spacing_makes_the_solve_infeasible() -> None:
    """Voices farther apart than max_spacing on every free vertical ⇒ the DP
    dies. Rejects a model whose spacing veto never fires (the fixture it must
    reject)."""
    cfg = replace(load_solver_config(), max_spacing=0)
    upper = _seed_end_voice(base_pos=40, low=-3, high=3, opening_degree=1, is_above=True)
    lower = _seed_end_voice(base_pos=0, low=-3, high=3, opening_degree=1, is_above=False)
    stat = measure_joint_k([upper, lower], metre=_METRE, config=cfg)
    assert not stat.feasible, (
        "a spacing ceiling no vertical can satisfy must make the solve "
        "infeasible"
    )
