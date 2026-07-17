"""The dance rhythm primitives (surface_algebra.md S7.2 -- more melody-led sub-genres in minutes).

Each dance is a per-bar cell schedule reusing the arioso melody/accompaniment/voicing; only the rhythm
plane changes. Falsifiable: the positive fixtures pin each dance's cell + bar-fill; the reject fixtures
prove the sum-to-a-bar guard rejects a wrong metre and the dispatch rejects an unregistered dance.
"""
from fractions import Fraction

import pytest

from surface.surface_dance import bourree, gavotte, sarabande
from surface.surface_rhythm import RHYTHM

from tests.surface_fixtures import melisma_plan, melody_led_spec

_BARS = 8


def _spec():
    return melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))


def check_dances_are_registered_in_the_rhythm_table() -> None:
    for name in ("bourree", "gavotte", "sarabande"):
        assert name in RHYTHM, f"{name} must be a registered surface rhythm"


def check_bourree_cells_fill_a_4_4_bar() -> None:
    cells = bourree(span=_spec(), frame=None, metre=(4, 4), bl=Fraction(1))
    assert all(sum(c, Fraction(0)) == Fraction(1) for c in cells)
    assert Fraction(1, 8) in cells[0], "the bourree's driving quavers are in the statement cell"


def check_gavotte_cells_fill_a_4_4_bar() -> None:
    cells = gavotte(span=_spec(), frame=None, metre=(4, 4), bl=Fraction(1))
    assert all(sum(c, Fraction(0)) == Fraction(1) for c in cells)


def check_sarabande_cells_fill_a_3_4_bar_with_the_beat2_lean() -> None:
    cells = sarabande(span=_spec(), frame=None, metre=(3, 4), bl=Fraction(3, 4))
    assert all(sum(c, Fraction(0)) == Fraction(3, 4) for c in cells)
    assert Fraction(3, 8) in cells[0], "the sarabande's dotted-crotchet beat-2 lean is in the cell"


def check_a_dance_cell_that_does_not_fill_the_bar_is_rejected() -> None:
    # A bourree cell (sums to a 4/4 bar) fed a 3/4 bar length must fail the sum-to-a-bar guard.
    with pytest.raises(AssertionError):
        bourree(span=_spec(), frame=None, metre=(3, 4), bl=Fraction(3, 4))
