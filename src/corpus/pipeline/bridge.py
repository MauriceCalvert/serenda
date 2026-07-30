"""Bridge a mined pattern to a head_gestures.yaml entry (sec.6).

A mined pattern is (signed degree intervals in tenths, durations). A head
entry is (interval_types, rhythm, archetype). We abstract intervals to
interval-types relative to the gesture's dominant direction, render durations
as whole-note fraction strings, and guess an archetype. character/metre_filter
are left blank -- those stay hand-authored (the corpus proposes, the operator
labels, sec.1.4).
"""
from fractions import Fraction
from typing import List, Tuple

from corpus.pipeline.constants import INTERVAL_TENTHS


def _net_direction(intervals: Tuple[int, ...]) -> int:
    """+1 ascending, -1 descending (by net displacement; first move breaks ties)."""
    net = sum(intervals)
    if net > 0:
        return 1
    if net < 0:
        return -1
    for interval in intervals:
        if interval > 0:
            return 1
        if interval < 0:
            return -1
    return 1


def interval_types(intervals: Tuple[int, ...]) -> Tuple[List[str], str]:
    """Map each interval to hold/step/skip/leap/back; return (types, direction)."""
    assert len(intervals) >= 1, "need at least one interval"
    direction = _net_direction(intervals)
    types: List[str] = []
    for interval in intervals:
        if interval == 0:
            types.append("hold")
            continue
        # degrees in the gesture direction; chromatic intervals round to nearest degree
        degrees = round(interval / INTERVAL_TENTHS)
        relative = degrees * direction
        if relative == 1:
            types.append("step")
        elif relative == 2:
            types.append("skip")
        elif relative >= 3:
            types.append("leap")
        elif relative <= -1:
            types.append("back")
        else:
            types.append("step")
    return types, ("ascending" if direction > 0 else "descending")


def archetype(intervals: Tuple[int, ...], types: List[str]) -> str:
    """Guess scalar / triadic / chromatic / rhythmic (sec.6)."""
    if any(interval % INTERVAL_TENTHS != 0 for interval in intervals):
        return "chromatic"
    if all(interval == 0 for interval in intervals):
        return "rhythmic"  # no pitch motion: identity is the rhythm
    degrees = [abs(interval) // INTERVAL_TENTHS for interval in intervals]
    if all(degree <= 1 for degree in degrees):
        return "scalar"
    if any(t in ("skip", "leap") for t in types):
        return "triadic"
    return "rhythmic"


def rhythm_strings(durations: Tuple[float, ...]) -> List[str]:
    """Whole-note durations as fraction strings, e.g. 0.125 -> '1/8'."""
    assert len(durations) >= 2, "need at least two durations"
    out: List[str] = []
    for duration in durations:
        assert duration > 0, f"duration must be > 0, got {duration}"
        fraction = Fraction(duration).limit_denominator(64)
        out.append(f"{fraction.numerator}/{fraction.denominator}")
    return out
