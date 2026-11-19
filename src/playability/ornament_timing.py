"""Decide whether a planned ornament can fit its calibrated attack spacing."""

from fractions import Fraction

from common.ticks import Ticks
from theory.tempo_seconds import seconds_of

_MS_PER_SECOND = 1000


def attack_spacing_allowed(*, duration: Fraction | Ticks, tempo_bpm: int, minimum_ms: int | None) -> bool:
    """An undeclared timing floor provides no calibration for this ornament."""
    if minimum_ms is None:
        return False
    minimum = Fraction(minimum_ms, _MS_PER_SECOND)
    return seconds_of(duration=duration, tempo_bpm=tempo_bpm) >= minimum  # lawcheck: L028 both sides are elapsed seconds
