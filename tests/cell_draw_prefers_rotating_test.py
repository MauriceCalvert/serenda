"""The cell draw PREFERS a rotating cell, and prefers is not requires
(operator ruling 2026-08-08; planner_authority.md S11.7c unit 2).

`spin_bar_figure` advances its anchor index once per statement, so a cell spanning the whole
bar pins every bar to `anchors[0]`: the rotation never turns and `rotation_anchors`' stated
purpose is inert in every bar of every piece. Measured before the repair: 5.33 statements per
bar from the retired generator against 1.00 from this draw.

**The repair is a RANKING, not a gate**, and the distinction is the whole design. A hard
">= 2 statements" filter empties the pool at 3/8 -- and a gate that can empty a legal metre is
a bug, not a tuning. So the already-shuffled pool is stable-sorted rotating-first: the seeded
shuffle still decides the order within each rank, non-rotating cells stay reachable behind the
rotating ones, and none of the three existing gates can be emptied by it.

The rejecting fixtures -- each FAILS on the unranked pool, or on a ranking written as a filter:

  * `check_a_rotating_cell_comes_FIRST` fails on the unranked pool, which leaves whatever the
    shuffle put first.
  * `check_a_NON_rotating_cell_is_still_REACHABLE` fails on a hard gate, which would drop the
    whole-bar cells entirely instead of ranking them behind.
  * `check_a_pool_with_NO_rotating_cell_is_unharmed` fails on a filter: the draw must still find
    the whole-bar cells rather than empty the pool -- the 3/8 case, where a hard rule empties a
    legal metre.
  * `check_the_order_WITHIN_each_rank_is_preserved` fails on an unstable sort, which would
    silently re-order the seeded shuffle and break determinism (A005).
"""
from fractions import Fraction

import pytest

from common.domain import GestureCell
from composition_model.device_schedule_cells import (
    _MIN_ROTATING_STATEMENTS,
    _rotates,
    _rotating_first,
)

# A 4/4 bar in whole-note units, the metre every measurement in S11.7c was taken at.
_BAR: Fraction = Fraction(1)
# A whole-bar cell: one statement, so the rotation index never advances.
_WHOLE = GestureCell(intervals=(2, 2, 1), durations=(Fraction(1, 4),) * 4)
# A half-bar cell: two statements, the least that turns the rotation.
_HALF = GestureCell(intervals=(2, 1), durations=(Fraction(1, 8),) * 3 + (Fraction(1, 8),))
# A quarter-bar cell: four statements.
_QUARTER = GestureCell(intervals=(1, 1), durations=(Fraction(1, 16),) * 3 + (Fraction(1, 16),))


def check_a_whole_bar_cell_does_NOT_rotate() -> None:
    """The defect's own shape: one statement per bar pins `anchors[0]` forever."""
    assert not _rotates(_WHOLE, _BAR), (
        "a cell spanning the whole bar states once, so the rotation cannot turn")


def check_a_cell_stating_TWICE_rotates() -> None:
    """Two statements is the threshold, and it is the least that moves the anchor index."""
    assert _rotates(_HALF, _BAR), (
        f"{_MIN_ROTATING_STATEMENTS} statements per bar must count as rotating")
    assert _rotates(_QUARTER, _BAR), "four statements per bar must count as rotating"


def check_the_threshold_is_STATEMENTS_not_note_count() -> None:
    """A long cell and a short one rotate identically if they tile the bar the same number of
    times. Falsifiable against any implementation keyed on len(intervals) or on duration."""
    long_half = GestureCell(
        intervals=(1,) * 7, durations=(Fraction(1, 16),) * 8)      # span 1/2, 8 notes
    assert _rotates(long_half, _BAR) == _rotates(_HALF, _BAR), (
        "rotation is decided by statements per bar, never by how many notes a statement has")


def check_a_HALF_bar_cell_does_not_rotate_in_a_HALF_bar_metre() -> None:
    """The same cell is rotating or not according to the BAR, not to itself -- which is why the
    threshold cannot be baked into the vocabulary and must be asked per metre."""
    assert not _rotates(_HALF, Fraction(1, 2)), (
        "in a half-note bar the half-bar cell states once and does not rotate")


def check_a_rotating_cell_comes_FIRST() -> None:
    """THE REJECT FIXTURE. With the whole-bar cells ahead of it in the shuffled pool, the
    rotating cell must still be drawn first -- the unranked pool returns `_WHOLE`."""
    got = _rotating_first([_WHOLE, _WHOLE, _HALF, _WHOLE], _BAR)
    assert got[0] is _HALF, (
        "a rotating cell must rank ahead of every whole-bar cell, whatever the shuffle did")


def check_a_NON_rotating_cell_is_still_REACHABLE() -> None:
    """PREFERS is not REQUIRES. Every cell survives the ranking -- a whole-bar cell is demoted,
    never dropped, so a later gate can still reach it."""
    pool = [_WHOLE, _HALF, _QUARTER]
    got = _rotating_first(pool, _BAR)
    assert len(got) == len(pool), f"the ranking must drop nothing; {len(pool)} -> {len(got)}"
    assert _WHOLE in got, "the whole-bar cell must remain reachable behind the rotating ones"


def check_a_pool_with_NO_rotating_cell_is_unharmed() -> None:
    """The 3/8 case, and the reason this is a sort rather than a fourth gate. Where nothing
    rotates, a hard rule would empty the pool and throw; the ranking returns every cell."""
    pool = [_WHOLE, _WHOLE]
    got = _rotating_first(pool, _BAR)
    assert got == pool, (
        f"with no rotating cell the pool must pass through untouched; got {len(got)} cells")


def check_the_order_WITHIN_each_rank_is_preserved() -> None:
    """Determinism (A005). The seeded shuffle decides the order inside each rank, so the sort
    must be STABLE -- an unstable one silently re-orders the seed's own decision."""
    a = GestureCell(intervals=(1,), durations=(Fraction(1, 4), Fraction(1, 4)))     # rotates
    b = GestureCell(intervals=(2,), durations=(Fraction(1, 4), Fraction(1, 4)))     # rotates
    c = GestureCell(intervals=(3, 1), durations=(Fraction(1, 2),) * 2)              # whole bar
    d = GestureCell(intervals=(4, 1), durations=(Fraction(1, 2),) * 2)              # whole bar
    got = _rotating_first([c, a, d, b], _BAR)
    assert got == [a, b, c, d], (
        f"rotating cells first, each rank in its shuffled order; got "
        f"{[x.intervals for x in got]}")


def check_a_zero_span_cell_is_REJECTED() -> None:
    """A cell with no duration would divide by zero and rank as infinitely rotating. It throws
    where the disagreement is rather than silently sorting to the front."""
    with pytest.raises(AssertionError, match="non-positive span"):
        _rotates(GestureCell(intervals=(), durations=()), _BAR)
