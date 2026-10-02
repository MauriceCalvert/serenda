"""weave.weave_march.copy_cells + the march owner (T1d.2f): a rotation plan's owner carries the running cell.

MUST REJECT: an owner given the sparser cell; an owner's cell swapping on alternate copies; a plan with no owner losing
the old odd-copy exchange; a tie handing the owner the bottom cell.
"""
from fractions import Fraction

from weave.weave_line import WeaveLine
from weave.weave_march import copy_cells

_E = Fraction(1, 8)
_DENSE = WeaveLine((1, 2, 3, 2), (_E,) * 4, (0, 1, 2, 1), "S[0:4]")
_SPARSE = WeaveLine((5, 4), (Fraction(1, 4),) * 2, (0, -1), "CS1[2:4]")


def check_the_owner_carries_the_running_cell_on_every_copy() -> None:
    for c in range(4):
        assert copy_cells(top=_SPARSE, bot=_DENSE, c=c, exchange=True, v_hi=0, runner=0) == (_DENSE, _SPARSE)
        assert copy_cells(top=_SPARSE, bot=_DENSE, c=c, exchange=True, v_hi=0, runner=1) == (_SPARSE, _DENSE)


def check_without_an_owner_the_cells_exchange_on_odd_copies_and_a_tie_keeps_the_top() -> None:
    assert copy_cells(top=_DENSE, bot=_SPARSE, c=0, exchange=True, v_hi=0, runner=None) == (_DENSE, _SPARSE)
    assert copy_cells(top=_DENSE, bot=_SPARSE, c=1, exchange=True, v_hi=0, runner=None) == (_SPARSE, _DENSE)
    tie = WeaveLine((3, 2, 1, 2), (_E,) * 4, (0, -1, -2, -1), "CS2[0:4]")
    assert copy_cells(top=_DENSE, bot=tie, c=1, exchange=True, v_hi=0, runner=0) == (_DENSE, tie)
