"""Pure rational recognition for the corpus timing axis (requantisation spec D1, S5.2b).

``rawOffset`` / ``rawDuration`` are already exact rationals for a well-sequenced source, so
the operation is to READ the rational a value already is -- not to snap it to the nearest
point of a dense lattice. The old quantisers' BFS reachable-sum lattice plus nearest-
neighbour argmin cannot work for mixed subdivisions (spec D1): float-keyed dedup on values
with no exact float representation fills it with near-duplicates, triplets densify it
combinatorially, and once dense every input sits a hair from SOME point, so the
binary-vs-triple choice flip-flops within a run. Do not reintroduce it.

Admissible denominators are those DIVIDING a grid, not merely bounded by one.
``Fraction(raw).limit_denominator(3840)`` would happily return 1/7 and dress performance
noise up as confident, wrong notation -- the failure D2/R2 exist to prevent.

The grids are passed in, so this module holds no policy and can be exercised against any
corpus DB. Standard library only; no project imports, by design (spec S5.2b).
"""
from __future__ import annotations

import bisect
from fractions import Fraction

# The notated note values: plain (2^-k), dotted (3*2^-k) and the triplet family (2^-k * 2/3),
# between a 64th and a breve. This is a definition of Western notation rather than a project
# knob, which is why it lives here beside the recognition rather than in `constants`.
# Double dots are deliberately ABSENT: the double-dotted eighths of spec S2.2 were an artefact
# of reading gate times, not a value the corpus notates (spec S3.6).
NOTATED: tuple[Fraction, ...] = tuple(sorted(
    {f for k in range(0, 8) for f in (Fraction(1, 1 << k), Fraction(3, 1 << k),
                                      Fraction(1, 3 << k), Fraction(2, 3 << k),
                                      Fraction(4, 3 << k))
     if Fraction(1, 64) <= f <= 2}))
_NOTATED_F: tuple[float, ...] = tuple(float(f) for f in NOTATED)


def nearest_notated(value: float) -> float:
    """The notated value closest to ``value``. Never returns None -- the caller decides
    whether the distance it had to travel is acceptable (spec D8/D9)."""
    i = bisect.bisect_left(_NOTATED_F, value)
    lo, hi = _NOTATED_F[max(i - 1, 0)], _NOTATED_F[min(i, len(_NOTATED_F) - 1)]
    return lo if abs(lo - value) <= abs(hi - value) else hi


def nearest_notated_capped(value: float, cap: float, eps: float) -> float | None:
    """The notated value closest to ``value`` among those ``<= cap``, else ``None``.

    The cap is the inter-onset interval: a note cannot sound past the next onset in its own
    voice, so this is what makes `Duration <= IOI` true by construction rather than by check.
    """
    upper = bisect.bisect_right(_NOTATED_F, cap + eps)
    if upper == 0:
        return None
    return min(_NOTATED_F[:upper], key=lambda c: abs(c - value))


def is_notated(value: float, eps: float) -> bool:
    """True when ``value`` is itself a notated value -- used to test whether the leftover of
    a recovery notates as a REST, which is what validates the guess (spec D9)."""
    i = bisect.bisect_left(_NOTATED_F, value - eps)
    return i < len(_NOTATED_F) and abs(_NOTATED_F[i] - value) < eps


def exact_on(value: float, grid: int, eps: float) -> bool:
    """True when ``value`` lands on a 1/``grid`` lattice point."""
    scaled = value * grid
    return abs(scaled - round(scaled)) < eps


def grid_of(value: float, grids: tuple[int, ...], eps: float) -> int | None:
    """The first grid in ``grids`` that ``value`` lands on exactly, else ``None``.

    ``grids`` is ordered coarsest-first: try the small denominator, escalate only on a clean
    failure (spec D2). ``None`` is the honest answer for a value on no admissible grid -- it
    is what marks a piece unquantisable, so it must never be softened into a nearest fit.

    ONSETS ONLY. Applying this to ``rawDuration`` would be meaningless: a gate time sits on
    the grid whenever the sequencer's tick does (1/192 and 1/480 both divide 3840), so a fit
    would say nothing about notatability (spec S3.6).
    """
    for grid in grids:
        if exact_on(value, grid, eps):
            return grid
    return None


def snap(value: float, grid: int) -> Fraction:
    """The exact rational ``value`` represents on ``grid``, in lowest terms.

    Meaningful only where ``exact_on(value, grid, eps)`` holds; the caller establishes that
    through ``note_grid``. Returning a Fraction rather than a float keeps the recognised
    value exact through any downstream arithmetic.
    """
    assert grid > 0, f"grid must be a positive integer lattice denominator, got {grid}"
    return Fraction(round(value * grid), grid)
