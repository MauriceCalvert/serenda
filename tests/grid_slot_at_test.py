# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""``theory.grid_harmony.slot_at`` bisects the grid's ascending starts: it returns the slot the old front-to-back scan
returned at every onset, a gap or an onset outside the grid asserts, and a grid whose slots overlap or descend is
refused when it is built (the bisection would read it wrongly)."""
from fractions import Fraction

import pytest

from common.domain import HarmonicGrid, HarmonicSlot
from common.testing.dto_builders import a_slot
from theory.grid_harmony import slot_at

_Q: Fraction = Fraction(1, 4)


def _scan(grid: HarmonicGrid, onset: Fraction) -> HarmonicSlot | None:
    return next((s for s in grid.slots if s.start <= onset < s.end), None)


def _grid() -> HarmonicGrid:
    """Uneven slots, triplet bounds and one gap ([3, 7/2) is not covered)."""
    bounds = [(Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(2, 3)), (Fraction(2, 3), Fraction(3)),
              (Fraction(7, 2), Fraction(4))]
    return HarmonicGrid(slots=tuple(a_slot(start=a, end=b, root_pc=i) for i, (a, b) in enumerate(bounds)))


def check_slot_at_equals_the_scan_everywhere() -> None:
    grid = _grid()
    onsets = [Fraction(n, 24) for n in range(0, 4 * 24)]
    covered = [t for t in onsets if _scan(grid, t) is not None]
    assert len(covered) == len(onsets) - 12, "the fixture's gap must hold onsets"
    assert all(slot_at(grid=grid, onset=t) is _scan(grid, t) for t in covered)


@pytest.mark.parametrize("onset", [Fraction(3), Fraction(13, 4), Fraction(4), Fraction(-1, 8)])
def check_slot_at_refuses_an_uncovered_onset(onset: Fraction) -> None:
    with pytest.raises(AssertionError, match="not covered"):
        slot_at(grid=_grid(), onset=onset)


@pytest.mark.parametrize("bounds", [
    [(Fraction(0), Fraction(1)), (Fraction(1, 2), Fraction(2))],     # overlapping
    [(Fraction(1), Fraction(2)), (Fraction(0), Fraction(1))],        # descending
    [(Fraction(0), Fraction(0)), (Fraction(0), Fraction(1))],        # an empty slot before another
])
def check_grid_refuses_slots_out_of_order(bounds: list[tuple[Fraction, Fraction]]) -> None:
    with pytest.raises(AssertionError, match="ascend without overlap"):
        HarmonicGrid(slots=tuple(a_slot(start=a, end=b) for a, b in bounds))
