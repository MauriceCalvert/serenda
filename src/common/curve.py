"""Curve primitives shared by the tension machinery -- normalise, integrate, resample, DTW.

These four existed only inside `chromatic/arc.py`, where the Farbood harmonic-tension model
uses them. The dramaturgic-arc measurement (#0207) needs the same four, so they are hoisted
here rather than written twice (A007): one implementation, and `arc.py` keeps its behaviour
byte-identical because its own tests gate the move.

They are deliberately plain: a curve is a `tuple[float, ...]` sampled at even positions, and
nothing here knows whether those positions are bars, regions or panels. That is what lets one
copy serve a per-REGION harmonic curve and a per-BAR dramaturgic one.
"""
from __future__ import annotations


def normalise(*, curve: tuple[float, ...]) -> tuple[float, ...]:
    """Scale a non-negative curve into [0, 1] by its own maximum -- SHAPE, not absolute
    level. An all-zero curve is returned unchanged: it has no shape to scale, and dividing
    by its peak would be a division by zero dressed up as a measurement."""
    peak: float = max(curve) if curve else 0.0
    if peak <= 0.0:
        return curve
    return tuple(value / peak for value in curve)


def leaky_integrate(*, curve: tuple[float, ...], retention: float,
                    initial: float) -> tuple[float, ...]:
    """Farbood temporal integration: tension is a WINDOWED response, not an instantaneous
    reading, so each point carries forward into the next.

    Causal on purpose -- a point is a function of its predecessors only, never of what
    follows. A listener at bar 12 has not heard bar 13.

    `initial` is REQUIRED, because the choice is a real one and a default hides it. Seed
    with 0.0 where the signal genuinely starts from rest, and with `curve[0]` where it does
    not: a zero seed on a curve that opens mid-level produces a STARTUP TRANSIENT, an
    asymptotic climb over the first several points that is the filter warming up and not
    the music. Measured on a deliberately flat 16-bar fixture, a zero seed reported a rise
    from 0.5 to 1.0 -- a whole nonexistent arch -- which is exactly the wrong answer for the
    consumer that most needs this to be honest (#0207).
    """
    assert 0.0 <= retention < 1.0, (
        f"retention {retention} must be in [0, 1): at 1.0 the integrator ignores its input "
        f"entirely and returns a flat curve at the seed")
    out: list[float] = []
    running: float = initial
    for value in curve:
        running = retention * running + (1.0 - retention) * value
        out.append(running)
    return tuple(out)


def resample(*, curve: tuple[float, ...], length: int) -> tuple[float, ...]:
    """Linearly resample `curve` to `length` points over normalised position."""
    assert curve, "cannot resample an empty curve"
    assert length >= 1, f"resample length {length} must be >= 1"
    if length == 1:
        return (curve[0],)
    src_last: int = len(curve) - 1
    out: list[float] = []
    for i in range(length):
        x: float = i / (length - 1) * src_last
        lo: int = int(x)
        hi: int = min(lo + 1, src_last)
        out.append(curve[lo] + (x - lo) * (curve[hi] - curve[lo]))
    return tuple(out)


def dtw_distance(*, a: tuple[float, ...], b: tuple[float, ...]) -> float:
    """Dynamic-time-warp distance between two curves; local cost is `|a - b|`.

    NOT path-length-normalised. Callers compare candidates of the same length, so the raw
    warp cost is the honest comparator; normalising would flatten exactly the difference
    between a curve that peaks late and one that peaks early.
    """
    assert a and b, "dtw needs non-empty curves"
    n, m = len(a), len(b)
    inf: float = float("inf")
    prev_row: list[float] = [inf] * (m + 1)
    prev_row[0] = 0.0
    cur_row: list[float] = [inf] * (m + 1)
    for i in range(1, n + 1):
        cur_row[0] = inf
        for j in range(1, m + 1):
            cost: float = abs(a[i - 1] - b[j - 1])
            cur_row[j] = cost + min(prev_row[j], cur_row[j - 1], prev_row[j - 1])
        prev_row, cur_row = cur_row, [inf] * (m + 1)
        prev_row[0] = inf
    return prev_row[m]                     # after the swap the completed row is here
