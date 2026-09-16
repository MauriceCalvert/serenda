"""The generator vocabulary lands on the subject generator's 1/16 tick lattice (#0419 moved the guard)."""

from fractions import Fraction

from common.constants_duration import VALID_DURATIONS as COMPOSED_DURATIONS
from theory.sg_constants_tables import VALID_DURATIONS, off_generator_lattice


def check_generator_vocabulary_is_on_the_lattice() -> None:
    assert off_generator_lattice(VALID_DURATIONS) == []


def check_composed_demisemiquaver_is_rejected() -> None:
    assert Fraction(1, 32) in COMPOSED_DURATIONS
    assert off_generator_lattice(COMPOSED_DURATIONS) == [Fraction(1, 32)]


def check_off_grid_fixture_is_rejected() -> None:
    fixture: frozenset[Fraction] = frozenset({Fraction(1, 8), Fraction(3, 64), Fraction(1, 12)})
    assert off_generator_lattice(fixture) == [Fraction(3, 64), Fraction(1, 12)]
