"""A figure's governing currency (`common.figure_currency`): the ONE rule the cell draw, the peer's
refusal gate (`serves_figure`) and the peer-rhythm mine all class a figure by. Every bin beside the
value just outside it, the tie rule the cell draw has always used, and the empty figure it must
refuse.
"""
from fractions import Fraction

import pytest

from common.domain import GestureCell
from common.figure_currency import FIGURE_CURRENCIES, cell_currency, modal_currency, modal_value

_8 = Fraction(1, 8)
_16 = Fraction(1, 16)


def check_each_bin_and_its_edges() -> None:
    assert modal_currency([_8, _8, _16]) == "8th"
    assert modal_currency([_16, _16, _8]) == "16th"
    assert modal_currency([Fraction(1, 32)] * 3) == "32nd"
    assert modal_currency([Fraction(1, 4)] * 2) == "other"
    # A dotted 8th is at the 8th ceiling: a quarter-ish value, never an 8th figure.
    assert modal_currency([Fraction(3, 16)] * 2) == "other"
    assert modal_currency([Fraction(3, 32)] * 2) == "8th", "the 8th floor is inclusive"
    assert modal_currency([Fraction(3, 64)] * 2) == "16th", "the 16th floor is inclusive"
    # A triplet 8th (1/12) falls in the 16th bin, a triplet 16th (1/24) in the 32nd.
    assert modal_currency([Fraction(1, 12)] * 3) == "16th"
    assert modal_currency([Fraction(1, 24)] * 3) == "32nd"


def check_a_tie_goes_to_the_value_met_first() -> None:
    """The cell draw's rule, kept exactly so no drawn cell changes class: prelude 3's
    1/16 3/16 1/16 3/16 is a 16th figure, and the same values the other way round are not."""
    assert modal_currency([_16, Fraction(3, 16), _16, Fraction(3, 16)]) == "16th"
    assert modal_currency([Fraction(3, 16), _16, Fraction(3, 16), _16]) == "other"
    assert modal_currency([_8, _16]) == "8th"


def check_the_modal_value_is_the_one_the_currency_bins() -> None:
    """figure_inventory reads the raw modal value; it must be exactly what the binning bins."""
    assert modal_value([_16, Fraction(3, 16), _16, Fraction(3, 16)]) == _16
    assert modal_value([_8, _8, _16]) == _8


def check_a_cell_is_classed_by_its_durations() -> None:
    cell = GestureCell(intervals=(7, -1), durations=(_8, _8, _8))
    assert cell_currency(cell) == modal_currency(cell.durations) == "8th"


def check_every_class_is_in_the_vocabulary() -> None:
    got = {modal_currency([v]) for v in (_8, _16, Fraction(1, 32), Fraction(1, 2))}
    assert got == set(FIGURE_CURRENCIES)


def check_rejects_an_empty_figure() -> None:
    with pytest.raises(AssertionError, match="no note values has no modal value"):
        modal_currency([])
