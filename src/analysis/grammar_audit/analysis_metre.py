"""Bind the metre of each attested span on the movement's unchanged time axis."""
from bisect import bisect_right
from fractions import Fraction
from typing import NamedTuple

from analysis.grammar_audit.audit_types import MetreChange, Score


class MetreMap(NamedTuple):
    changes: tuple[MetreChange, ...]

    def at(self, time: Fraction) -> MetreChange | None:
        coordinates = tuple(event.at for event in self.changes)
        index = bisect_right(coordinates, time) - 1
        return self.changes[index] if index >= 0 else None


def bind_metre(score: Score) -> MetreMap | None:
    numerator, denominator = score.movement.numerator, score.movement.denominator
    initial = () if numerator is None or denominator is None else (MetreChange(Fraction(0), numerator, denominator),)
    assert all(item.at >= 0 for item in score.metre_changes), "negative local metre coordinate"
    changes = initial + tuple(item for item in score.metre_changes if item.at > 0 or not initial)
    assert all(item.numerator > 1 and item.denominator > 0 for item in changes), "invalid local metre"
    assert all(left.at < right.at for left, right in zip(changes, changes[1:])), "unordered metre changes"
    return MetreMap(changes) if changes else None
