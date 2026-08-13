"""planner.develop_schedule: the ground's per-bar develop draw, made falsifiable. The two operator
rulings of 2026-08-13 (planner_authority.md S12) and one register fact fully specify it:

  * travel is UNRESTRICTED -- a marching run has no length at which it is wrong;
  * NO three identical consecutive bars -- so state runs cap at two (a marching bar never repeats);
  * opposite travels are separated by a state pivot, so the +-12 register lift never leaps two
    octaves at a run seam.
"""
import random
from itertools import groupby

from planner.develop_schedule import (
    _MAX_STATE_RUN,
    _OPPOSITE,
    _STATE,
    _TRAVEL,
    plan_develop_runs,
)


def _runs(sched: tuple[str, ...]) -> list[tuple[str, int]]:
    return [(k, len(list(g))) for k, g in groupby(sched)]


def check_length_and_membership() -> None:
    for seed in range(20):
        sched = plan_develop_runs(bars=32, rng=random.Random(seed))
        assert len(sched) == 32, f"schedule must cover every bar, got {len(sched)} at seed {seed}"
        assert set(sched) <= {_STATE, *_TRAVEL}, f"unknown mode at seed {seed}: {set(sched)}"


def check_no_state_run_exceeds_two() -> None:
    """THE REJECT FIXTURE for 'three identical bars'. Only a state run over static harmony can
    triplicate a bar; capping state at two makes it impossible. Falsifiable against an uncapped
    draw, which would eventually emit a state run of three."""
    for seed in range(80):
        state_runs = [n for m, n in _runs(plan_develop_runs(bars=48, rng=random.Random(seed)))
                      if m == _STATE]
        assert all(n <= _MAX_STATE_RUN for n in state_runs), (
            f"state run exceeds {_MAX_STATE_RUN} at seed {seed}: {state_runs}")


def check_travel_is_unrestricted() -> None:
    """A marching run is free to exceed the retired cap of three -- the whole point of the ruling.
    Falsifiable against a draw that caps travel at three (the old _MAX_DEVELOP_RUN)."""
    longest = max(
        (n for seed in range(200)
         for m, n in _runs(plan_develop_runs(bars=48, rng=random.Random(seed))) if m in _TRAVEL),
        default=0)
    assert longest > 3, f"travel runs must be free to exceed 3 bars; longest seen was {longest}"


def check_opposite_travels_never_abut() -> None:
    """A descend never seams straight into an ascend (or vice versa): a state pivot separates them,
    so the register lift never leaps two octaves at the join. Falsifiable against a draw that lets
    them abut."""
    for seed in range(80):
        modes = [m for m, _n in _runs(plan_develop_runs(bars=48, rng=random.Random(seed)))]
        for a, b in zip(modes, modes[1:]):
            assert not (a in _TRAVEL and b == _OPPOSITE.get(a)), (
                f"opposite travels abut at seed {seed}: {modes}")


def check_all_three_modes_are_drawn() -> None:
    """The ground arpeggiates, climbs AND descends -- prefers is not pins. Over a long span all
    three modes appear, not one mode for the whole length (the defect this unit exists to end)."""
    sched = plan_develop_runs(bars=64, rng=random.Random(1))
    assert set(sched) == {_STATE, *_TRAVEL}, f"all three modes must be drawn, got {set(sched)}"


def check_deterministic() -> None:
    """A005: same seed, same schedule -- the draw is the planner's, realisation is a pure
    consumer."""
    assert (plan_develop_runs(bars=32, rng=random.Random(7))
            == plan_develop_runs(bars=32, rng=random.Random(7)))


def check_zero_bars_is_empty() -> None:
    """A degenerate span draws nothing rather than looping or throwing."""
    assert plan_develop_runs(bars=0, rng=random.Random(0)) == ()
