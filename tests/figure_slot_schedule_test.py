"""planner.figure_slot_schedule: the ground's per-bar figure draw (head vs companion), made
falsifiable (planner_authority.md S13). The schedule opens on the HEAD, alternates in
section-sized runs, and covers every bar -- so a real prelude presents two figures across its
ground instead of one cell for its whole length.
"""
import random
from itertools import groupby

from planner.figure_slot_schedule import (
    FIGURE_COMPANION,
    FIGURE_HEAD,
    _FIGURE_RUN,
    plan_figure_runs,
    plan_ground_figure_slots,
)


def _runs(sched: tuple[int, ...]) -> list[tuple[int, int]]:
    return [(k, len(list(g))) for k, g in groupby(sched)]


def check_length_and_membership() -> None:
    for seed in range(20):
        sched = plan_figure_runs(bars=33, rng=random.Random(seed))
        assert len(sched) == 33, f"schedule must cover every bar, got {len(sched)} at seed {seed}"
        assert set(sched) <= {FIGURE_HEAD, FIGURE_COMPANION}, f"unknown slot at seed {seed}"


def check_opens_on_the_head() -> None:
    """The ground states the piece's identity figure first. Falsifiable against a draw that could
    open on the companion."""
    for seed in range(40):
        assert plan_figure_runs(bars=33, rng=random.Random(seed))[0] == FIGURE_HEAD, (
            f"ground must open on the head at seed {seed}")


def check_runs_alternate() -> None:
    """THE REJECT FIXTURE: two adjacent runs are never the same slot (else they would be one run,
    and the figure would not change at that seam). Falsifiable against a draw that repeats a slot
    across a run boundary."""
    for seed in range(80):
        slots = [s for s, _n in _runs(plan_figure_runs(bars=48, rng=random.Random(seed)))]
        for a, b in zip(slots, slots[1:]):
            assert a != b, f"adjacent runs share a slot at seed {seed}: {slots}"


def check_runs_are_section_sized() -> None:
    """Every run but the last (which the bar count may truncate) sits in the draw band -- a figure
    section, not a bar-flip. Falsifiable against a draw that emits a one-bar run mid-ground."""
    lo, hi = _FIGURE_RUN
    for seed in range(80):
        runs = _runs(plan_figure_runs(bars=48, rng=random.Random(seed)))
        for _slot, n in runs[:-1]:
            assert lo <= n <= hi, f"interior run {n} out of band [{lo},{hi}] at seed {seed}"
        assert runs[-1][1] <= hi, f"final run {runs[-1][1]} exceeds {hi} at seed {seed}"


def check_long_ground_draws_both_figures() -> None:
    """The whole point: over a ground long enough for a companion run, BOTH figures appear -- the
    ground is not one cell for its length. Falsifiable against a draw pinned to the head."""
    for seed in range(20):
        assert set(plan_figure_runs(bars=48, rng=random.Random(seed))) == {FIGURE_HEAD, FIGURE_COMPANION}, (
            f"a long ground must draw both figures at seed {seed}")


def check_short_ground_stays_all_head() -> None:
    """A ground too short for even one head run never reaches the companion -- the seat pass then
    takes the byte-identical single-cell path. Falsifiable against a draw that flips to the
    companion inside the first (head) run."""
    lo, _hi = _FIGURE_RUN
    sched = plan_figure_runs(bars=lo - 1, rng=random.Random(3))
    assert set(sched) == {FIGURE_HEAD}, f"a sub-run-length ground must stay all head, got {sched}"


def check_deterministic() -> None:
    """A005: same seed, same schedule."""
    assert (plan_figure_runs(bars=33, rng=random.Random(7))
            == plan_figure_runs(bars=33, rng=random.Random(7)))


def check_zero_bars_is_empty() -> None:
    assert plan_figure_runs(bars=0, rng=random.Random(0)) == ()


def check_slots_map_covers_each_ground_once() -> None:
    """The union map keys exactly the ground bars, and each ground's slot at its start is HEAD
    (each ground opens on the head). Two grounds are scheduled independently (offset by start)."""
    grounds = [(2, 33), (40, 20)]
    slots = plan_ground_figure_slots(ground_blocks=grounds, seed=1000, salt=99)
    assert set(slots) == set(range(2, 35)) | set(range(40, 60)), "map does not key exactly the grounds"
    assert slots[2] == FIGURE_HEAD and slots[40] == FIGURE_HEAD, "each ground must open on the head"


def check_empty_grounds_is_empty_map() -> None:
    """No schedulable ground (a non-mined genre) -> empty map -> the seat pass's head-only path."""
    assert plan_ground_figure_slots(ground_blocks=[], seed=1, salt=1) == {}


def check_slots_map_is_deterministic() -> None:
    g = [(2, 33)]
    assert (plan_ground_figure_slots(ground_blocks=g, seed=5, salt=7)
            == plan_ground_figure_slots(ground_blocks=g, seed=5, salt=7))
