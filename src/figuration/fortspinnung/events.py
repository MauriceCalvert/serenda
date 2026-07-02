"""The period event type -- shared by the pure core so voices can live in
separate modules without an import cycle (period <-> bass)."""

from fractions import Fraction
from typing import NamedTuple


class PeriodEvent(NamedTuple):
    onset: Fraction
    duration: Fraction
    midi: int
    voice: int  # 0 = the figure (soprano), 1 = the bass
