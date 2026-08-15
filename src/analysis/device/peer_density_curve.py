"""The peer-density measurement's admission floor and its POSITION CURVE.

A fourth module beside `extract_peer_rhythm` / `_io` / `_types` for the M008 size cap, and a
cohesive one: the floor and the curve are the same fact seen twice. The floor says how many
two-voice bars make a rate rather than an accident; the curve bins exactly that many positions,
so every admitted movement fills every bin. They cannot drift apart because the second is
defined from the first.

`extract_peer_rhythm` imports both; nothing imports back (one-way, no cycle).
"""
from __future__ import annotations

import statistics

# Admission floor for the DENSITY population: a movement must sound BOTH voices together in at
# least this many bars for its per-piece onset ratio to be a rate rather than an accident. It
# is the engine's own minimum piece length (`extract_cell_vocab._MIN_CELL_BARS`).
MIN_TWO_VOICE_BARS: int = 8

# The DENSITY CURVE's resolution, in equal position bins across a movement's two-voice bars.
# It is `MIN_TWO_VOICE_BARS` and NOT a new number, by construction: the admission floor already
# guarantees every movement in the population holds at least this many bars, so every bin holds
# at least one bar and no movement contributes an empty one. A finer grid would have to invent a
# second, higher floor and drop movements to keep it honest -- resolution bought by discarding
# evidence. A coarser one would throw away shape the floor already pays for.
CURVE_BINS: int = MIN_TWO_VOICE_BARS


def density_curve(ratios: list[float]) -> tuple[float, ...]:
    """The movement's peer density as a POSITION TRAJECTORY: the median peer:figure onset ratio
    within each of `CURVE_BINS` equal position bins, in bar order.

    The movement's `density` is this curve's midpoint with its SHAPE discarded -- and the shape
    is precisely what a density lift is made of. Bach's density-arch preludes hold a flat body
    and then lift late: BWV 850's peer doubles in the final eighth, BWV 848's lifts 2.25x over
    the last three eighths and SUSTAINS it, both at a constant 16th currency, so the lift is
    carried by the peer filling in rather than by the figure accelerating. A median reports that
    2x rise as one flat number, which is why a consumer drawing from `density` alone can only
    ever build a stationary peer.

    Emitted in the same units as `density`, so a consumer normalises the shape against the
    population exactly as it already normalises the scalar -- the mine stays descriptive and the
    planner stays interpretive. NOTE for that consumer: the population has no common trajectory
    (37% flat, 29% rising, 17% falling, 16% arch; mean shape essentially flat), so the drawable
    thing is a CLASS, never the population's average."""
    n: int = len(ratios)
    assert n >= CURVE_BINS, (
        f"a density curve needs at least {CURVE_BINS} two-voice bars, one per bin, got {n}. "
        f"Apply the MIN_TWO_VOICE_BARS admission floor before asking for a curve; never pad a "
        f"bin, which would author a density the movement does not state")
    out: list[float] = []
    for i in range(CURVE_BINS):
        lo: int = i * n // CURVE_BINS
        hi: int = (i + 1) * n // CURVE_BINS
        assert hi > lo, (
            f"position bin {i} over {n} bars is empty; the admission floor is supposed to make "
            f"this unreachable")
        out.append(round(statistics.median(ratios[lo:hi]), 4))
    return tuple(out)
