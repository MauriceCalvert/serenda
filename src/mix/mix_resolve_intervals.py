"""Interval algebra over half-open whole-note spans (render_mix spec section 4).

The lead timeline and the subject-statement exemption both reduce to unions and
differences of half-open ``[lo, hi)`` intervals; these two pure helpers are the
shared kernel the timeline and ride builders lean on.
"""
from fractions import Fraction


def _merge_intervals(
    intervals: list[tuple[Fraction, Fraction]],
) -> tuple[tuple[Fraction, Fraction], ...]:
    """The union of half-open ``[lo, hi)`` intervals, sorted and merged (touching
    or overlapping intervals coalesce)."""
    if not intervals:
        return ()
    ordered: list[tuple[Fraction, Fraction]] = sorted(intervals)
    out: list[tuple[Fraction, Fraction]] = [ordered[0]]
    for lo, hi in ordered[1:]:
        prev_lo, prev_hi = out[-1]
        if lo <= prev_hi:
            out[-1] = (prev_lo, max(prev_hi, hi))
        else:
            out.append((lo, hi))
    return tuple(out)


def _subtract_intervals(
    a: tuple[tuple[Fraction, Fraction], ...],
    b: tuple[tuple[Fraction, Fraction], ...],
) -> tuple[tuple[Fraction, Fraction], ...]:
    """``a`` minus ``b`` -- the parts of the (merged, sorted) intervals ``a`` not
    covered by the (merged, sorted) intervals ``b``."""
    if not b:
        return tuple(a)
    out: list[tuple[Fraction, Fraction]] = []
    for lo, hi in a:
        cursor: Fraction = lo
        for blo, bhi in b:
            if bhi <= cursor or blo >= hi:
                continue
            if blo > cursor:
                out.append((cursor, blo))
            cursor = max(cursor, bhi)
            if cursor >= hi:
                break
        if cursor < hi:
            out.append((cursor, hi))
    return tuple(out)
