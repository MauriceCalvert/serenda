"""Detect sounding bars that contain only one note in a single line."""
from collections import Counter
from collections.abc import Iterable
from fractions import Fraction
from itertools import accumulate
from math import ceil


def no_single_note_bars(spans: Iterable[tuple[Fraction, Fraction]], *, bar: Fraction) -> bool:
    """Count notes overlapping each bar. A release on the barline ends the prior bar."""
    by_bar = Counter(index for start, end in spans for index in range(start // bar, ceil(end / bar)))
    return all(count > 1 for count in by_bar.values())


def rhythm_has_no_single_note_bars(durations: Iterable[Fraction], *, bar: Fraction) -> bool:
    bounds = (Fraction(0), *accumulate(durations))
    return no_single_note_bars(zip(bounds, bounds[1:]), bar=bar)
