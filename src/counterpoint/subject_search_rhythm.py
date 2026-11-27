"""The metre-free duration grid of an unmetered subject, and the window a frozen line is solved on."""
from fractions import Fraction

from common.constants import QUARTERS_PER_WHOLE, SUBJECT_SWEEP_NOTE_COUNTS
from counterpoint.duration_window import DurationWindow, default_window
from theory.metre_beats import subdivision_length

QUARTER: Fraction = Fraction(1, QUARTERS_PER_WHOLE)
NOTE_COUNTS: range = SUBJECT_SWEEP_NOTE_COUNTS
QUARTER_COUNTS: tuple[int, ...] = (2, 3, 4, 6, 8)
SUBJECT_NOTE_UNIT: Fraction = default_window().unit
_FINE_GRID_DIVISOR: int = 2


def frozen_window(*lines: tuple[Fraction, ...] | list[Fraction], metre: tuple[int, int]) -> DurationWindow:
    """Carry the frozen lines and the frame metric sampling grid."""
    base = default_window()
    unit = min(base.unit, Fraction(subdivision_length(metre=metre)))
    values = [value for line in lines for value in line]
    if any(value % unit for value in values):
        unit /= _FINE_GRID_DIVISOR
    assert all(value > 0 and not value % unit for value in values), f"off-grid frozen subject values: {values}"
    return DurationWindow(longest=base.longest, ratiospan=unit / base.longest)
