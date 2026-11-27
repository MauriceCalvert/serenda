"""Draw a rhythm within a note-count and duration budget, without a metre."""
from fractions import Fraction
from functools import lru_cache
from random import Random

from common.constants import QUARTERS_PER_WHOLE, SUBJECT_SWEEP_NOTE_COUNTS
from counterpoint.duration_window import CORPUS_NOTE_VALUE_SHARE, DurationWindow, default_window
from theory.metre_beats import subdivision_length

QUARTER: Fraction = Fraction(1, QUARTERS_PER_WHOLE)
NOTE_COUNTS: range = SUBJECT_SWEEP_NOTE_COUNTS
QUARTER_COUNTS: tuple[int, ...] = (2, 3, 4, 6, 8)
_FINE_GRID_DIVISOR: int = 2


def search_grid(*, count: int, span: Fraction) -> Fraction:
    """Use the corpus grid, refined for a count that cannot fit on that grid."""
    unit = default_window().unit
    return unit if count * unit <= span else unit / _FINE_GRID_DIVISOR


def frozen_window(*lines: tuple[Fraction, ...] | list[Fraction], metre: tuple[int, int]) -> DurationWindow:
    """Carry the frozen lines and the frame metric sampling grid."""
    base = default_window()
    unit = min(base.unit, Fraction(subdivision_length(metre=metre)))
    values = [value for line in lines for value in line]
    if any(value % unit for value in values):
        unit /= _FINE_GRID_DIVISOR
    assert all(value > 0 and not value % unit for value in values), f"off-grid frozen subject values: {values}"
    return DurationWindow(longest=base.longest, ratiospan=unit / base.longest)


def _weight(cells: int, unit: Fraction) -> float:
    return CORPUS_NOTE_VALUE_SHARE.get(cells * unit, min(CORPUS_NOTE_VALUE_SHARE.values()))


@lru_cache(maxsize=None)
def _rhythm_mass(notes: int, cells: int, unit: Fraction) -> float:
    if notes == 1:
        return _weight(cells, unit)
    return sum(_weight(k, unit) * _rhythm_mass(notes - 1, cells - k, unit)
               for k in range(1, cells - notes + 2))


def draw_rhythm(*, count: int, cells: int, final: int, unit: Fraction, rng: Random) -> tuple[Fraction, ...]:
    """Draw corpus-weighted partitions conditional on filling the duration exactly."""
    remaining = cells - final
    durations: list[Fraction] = []
    for notes_left in range(count - 1, 1, -1):
        choices = range(1, remaining - notes_left + 2)
        weights = [_weight(k, unit) * _rhythm_mass(notes_left - 1, remaining - k, unit) for k in choices]
        value, = rng.choices(choices, weights)
        durations.append(value * unit)
        remaining -= value
    return (*durations, remaining * unit, final * unit)
