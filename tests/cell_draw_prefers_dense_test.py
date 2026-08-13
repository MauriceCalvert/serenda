"""The cell draw PREFERS a cell that clears the density floor, and prefers is not requires
(operator ruling 2026-08-13; planner_authority.md S11.11).

A cell's notes/bar is note-count x statements-per-bar, and the mined pool at 4/4 runs 3 -> 32
(a gentle arpeggio to a wall-to-wall toccata). A plain draw lands anywhere on that spread, and
below ~16 the piece is thinner than any Bach prelude -- seed 1000's `(-1, 2)` cell (3 notes, two
statements, 6 notes/bar) came out at 8.6 against Bach's boredom-dashboard p10 of 15.69.

**The repair is a RANKING, not a gate**, and the distinction is the whole design. A hard floor
empties the pool wherever no cell clears it -- and a gate that can empty a legal metre is a bug,
not a tuning (the retired ">= 2 statements" rule empties the pool at 3/8). So the already-shuffled
pool is stable-sorted dense-first: the seeded shuffle still decides the order within each rank,
below-floor cells stay reachable behind the dense ones, and none of the three existing gates can be
emptied by it. This SUPERSEDES the 2026-08-08 rotating-first ranking, which demoted exactly the
whole-bar dense figures the density goal needs.

The rejecting fixtures -- each FAILS on the unranked pool, or on a ranking written as a filter or a
full-density sort:

  * `check_notes_per_bar_is_NOTES_times_statements` fails on any key read off statements alone.
  * `check_a_below_floor_cell_is_DEMOTED_behind_a_cleared_one` fails on the unranked pool, which
    leaves whatever the shuffle put first.
  * `check_a_below_floor_cell_is_still_REACHABLE` fails on a hard gate, which would drop the sparse
    cells entirely instead of ranking them behind.
  * `check_a_pool_with_NO_cleared_cell_is_unharmed` fails on a filter: the draw must still find the
    sparse cells rather than empty the pool -- the 3/8 case, where a hard rule empties a legal metre.
  * `check_the_order_WITHIN_each_rank_is_preserved` fails on an unstable sort OR a full notes/bar
    sort, either of which silently re-orders the seeded shuffle and breaks determinism (A005).
"""
from fractions import Fraction

import pytest

from common.domain import GestureCell
from composition_model.device_schedule_cells import (
    _DENSITY_FLOOR_NPB,
    _dense_first,
    _notes_per_bar,
)

# A 4/4 bar in whole-note units, the metre every measurement in S11.11 was taken at.
_BAR: Fraction = Fraction(1)
# Clears the floor: 16 sixteenths across the whole bar -> 16 notes/bar (BWV855's shape).
_DENSE_WHOLE = GestureCell(intervals=(1,) * 15, durations=(Fraction(1, 16),) * 16)
# Clears the floor a different way: a quarter-bar cell stated four times -> 4 x 4 = 16 (BWV807's).
_DENSE_QUARTER = GestureCell(intervals=(1, 1, 1), durations=(Fraction(1, 16),) * 4)
# Below the floor: a whole-bar cell of 4 quarter-notes -> 4 notes/bar.
_SPARSE = GestureCell(intervals=(2, 2, 1), durations=(Fraction(1, 4),) * 4)
# Below the floor, and the SAME statements/bar (four) as _DENSE_QUARTER but half the notes -> 8.
_QUARTER_2NOTE = GestureCell(intervals=(1,), durations=(Fraction(1, 8),) * 2)


def check_the_floor_is_Bachs_p10_rounded() -> None:
    """The line is 16 -- Bach's boredom-dashboard p10 (15.69) rounded to the integer the mined pool
    is valued in, and the natural cut of the {3,4,6,8} | {16,32} gap."""
    assert _DENSITY_FLOOR_NPB == 16, "the density floor is 16 notes/bar (planner_authority.md S11.11a)"


def check_notes_per_bar_is_NOTES_times_statements() -> None:
    """The floor is notes per bar, not statements per bar. Two cells with the SAME statements per
    bar but different note counts must get different notes/bar -- falsifiable against any
    implementation keyed on statements alone."""
    assert _notes_per_bar(_DENSE_QUARTER, _BAR) == 16      # four statements x four notes
    assert _notes_per_bar(_QUARTER_2NOTE, _BAR) == 8       # four statements x two notes
    assert _notes_per_bar(_DENSE_QUARTER, _BAR) != _notes_per_bar(_QUARTER_2NOTE, _BAR), (
        "notes/bar must separate cells that state equally often but carry different note counts")


def check_the_same_cell_clears_or_not_by_the_BAR_not_itself() -> None:
    """notes/bar is decided by the composing bar, not the cell alone -- which is why the floor is
    asked per metre and cannot be baked into the vocabulary. The quarter-bar dense cell clears at
    4/4 and does not in a half-note bar."""
    assert _notes_per_bar(_DENSE_QUARTER, _BAR) == 16
    assert _notes_per_bar(_DENSE_QUARTER, Fraction(1, 2)) == 8


def check_a_below_floor_cell_is_DEMOTED_behind_a_cleared_one() -> None:
    """THE REJECT FIXTURE. With sparse cells ahead of it in the shuffled pool, the cell that clears
    the floor must still come first -- the un-floored pool returns whatever the shuffle left in
    front (`_SPARSE`)."""
    got = _dense_first([_SPARSE, _SPARSE, _DENSE_WHOLE, _SPARSE], _BAR)
    assert got[0] is _DENSE_WHOLE, (
        "a cell clearing the density floor must rank ahead of every below-floor cell")


def check_a_below_floor_cell_is_still_REACHABLE() -> None:
    """PREFERS is not REQUIRES. Every cell survives the ranking -- a sparse cell is demoted, never
    dropped, so the range still reaches the moderate figures below 16."""
    pool = [_DENSE_WHOLE, _SPARSE, _DENSE_QUARTER]
    got = _dense_first(pool, _BAR)
    assert len(got) == len(pool), f"the ranking must drop nothing; {len(pool)} -> {len(got)}"
    assert _SPARSE in got, "the below-floor cell must remain reachable behind the dense ones"


def check_a_pool_with_NO_cleared_cell_is_unharmed() -> None:
    """The reason this is a sort rather than a fourth gate. Where nothing clears the floor a hard
    rule would empty the pool and throw; the ranking returns every cell, order preserved."""
    pool = [_SPARSE, _QUARTER_2NOTE]
    got = _dense_first(pool, _BAR)
    assert got == pool, (
        f"with no cleared cell the pool must pass through untouched; got {len(got)} cells")


def check_the_order_WITHIN_each_rank_is_preserved() -> None:
    """Determinism (A005). The seeded shuffle decides the order inside each rank, so the sort must
    be STABLE and keyed only on the floor -- an unstable sort, or a full notes/bar sort, silently
    re-orders the seed's own decision. Input order in the below-floor rank is [4, 8]; a descending
    density sort would re-emit it as [8, 4]."""
    got = _dense_first([_SPARSE, _DENSE_WHOLE, _QUARTER_2NOTE, _DENSE_QUARTER], _BAR)
    assert got == [_DENSE_WHOLE, _DENSE_QUARTER, _SPARSE, _QUARTER_2NOTE], (
        f"cleared cells first, each rank in its shuffled order; got "
        f"{[x.intervals for x in got]}")


def check_a_zero_span_cell_is_REJECTED() -> None:
    """A cell with no duration would divide by zero and rank as infinitely dense. It throws where
    the disagreement is rather than silently sorting to the front."""
    with pytest.raises(AssertionError, match="non-positive span"):
        _notes_per_bar(GestureCell(intervals=(), durations=()), _BAR)
