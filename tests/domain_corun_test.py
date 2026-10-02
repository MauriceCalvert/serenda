"""common.domain_corun: the co-run's plan types (stage A3b, design S2.3, S3.4).

MUST REJECT (design S5; A3b.3): a pace class outside {B, F, C}; three B bars running; direction 0; a shape outside
{line, outline} (the retired `inv` above all), in the material or the turn; a turn window with no notes.
"""
from fractions import Fraction

import pytest

from common.domain_corun import CORUN_DERIVATIONS, CoRunMaterial, CoRunTurn

_NOTE = ((Fraction(0), Fraction(1, 16), 48, 1),)


def _material(**over) -> CoRunMaterial:
    fields = dict(member="BWV 821", pace=("B", "F", "C"), direction=1, shape="line")
    fields.update(over)
    return CoRunMaterial(**fields)


def check_the_registered_paces_are_accepted() -> None:
    for pace in (("C", "F", "C", "F"), ("F", "B", "F"), ("B", "B", "F", "F", "C"), ("B", "F")):
        assert _material(pace=pace).pace == pace


def check_a_class_outside_bfc_is_refused() -> None:
    with pytest.raises(AssertionError, match="one class of"):
        _material(pace=("B", "X", "C"))


def check_three_b_bars_running_are_refused() -> None:
    with pytest.raises(AssertionError, match="more than 2 B bars running"):
        _material(pace=("B", "B", "B", "F"))


def check_direction_zero_is_refused() -> None:
    with pytest.raises(AssertionError, match="is not \\+1 or -1"):
        _material(direction=0)


def check_the_shape_is_one_of_the_derivations() -> None:
    assert CORUN_DERIVATIONS == ("line", "outline")
    assert {_material(shape=s).shape for s in CORUN_DERIVATIONS} == set(CORUN_DERIVATIONS)
    for retired in ("inv", "run+", "run-", ""):
        with pytest.raises(AssertionError, match="is not one of"):
            _material(shape=retired)


def check_a_turn_holds_its_shape_and_its_notes() -> None:
    assert CoRunTurn(derivation="outline", windows=(((20, 0), _NOTE),)).derivation == "outline"
    with pytest.raises(AssertionError, match="is not one of"):
        CoRunTurn(derivation="inv", windows=(((20, 0), _NOTE),))
    with pytest.raises(AssertionError, match="every planned window holds notes"):
        CoRunTurn(derivation="line", windows=(((20, 0), ()),))
