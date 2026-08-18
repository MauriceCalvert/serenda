# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Score-and-keep-a-pool head selection (design S11.6 items 1-3).

"Dedup" has no clean meaning on exact shapes -- all 80,542 enumerated shapes are
distinct (S11.5 measured), so the reduction is the SG's proven gate-and-pick shape:
score every candidate shape for memorability (counterpoint.select, band-normalised),
keep the top KOPFMOTIV_MIN_POOL as full heads. The pool is STRATIFIED across note
counts (round-robin, best shape of each count in turn) so one length cannot
monopolise it -- the cross-length ranking still happens downstream where the
band-normalised score lets a genuinely richer long head win -- and, within each
count, across NET DIRECTION (ascending/descending picks alternate): the score is
direction-symmetric but the invertibility corridor is not (a rising head drags the
capped CS upward through the banned parallel families, S11.11), so an unbalanced
pool let the certified survivors skew all-descending.

Rhythm is not yet a scored axis (S11.3: shape first, rhythm a later refinement), so
each pooled shape takes the next window-legal km-template rhythm of its note count in
catalogue order (frequency-ranked for the mined `running` family), CYCLING through
the catalogue so the pool spreads across the mined rhythms instead of collapsing
onto the single most frequent one.

The score ties in wide bands (many shapes share {variety, changes, leap} counts), so
the tie-break is a DRAW, not lexicographic order -- lexicographic filled the whole
pool with `(0, -5, ...)` falling-sixth openers (measured). *rng* shuffles each
count's shapes before the stable score sort, making pool membership a uniform draw
within each tied band -- gate-and-pick's own move, seeded per sweep unit so each
unit pins a different memorable pool (offline library fill; per-seed determinism is
not required of the solver, design S7)."""

import random
from fractions import Fraction

from theory.sg_constants import KOPFMOTIV_MIN_POOL

from counterpoint.duration_window import DurationWindow
from counterpoint.head import Head, head_shapes
from counterpoint.head_rhythms import head_rhythms
from counterpoint.select import kopfmotiv_interest


def _ranked_shapes_by_count(
    counts: list[int], contour: str, rng: random.Random | None,
) -> dict[int, list[tuple[int, ...]]]:
    """Per note count, its shapes sorted by memorability (desc). Within a tied score
    band the order is *rng*'s draw (stable sort over a shuffle); None keeps the
    enumeration order -- deterministic, for tests."""
    ranked: dict[int, list[tuple[int, ...]]] = {}
    for n in counts:
        shapes: list[tuple[int, ...]] = head_shapes(n)
        if rng is not None:
            rng.shuffle(shapes)
        scored: list[tuple[float, tuple[int, ...]]] = [
            (kopfmotiv_interest(list(shape), contour=contour), shape)
            for shape in shapes
        ]
        scored.sort(key=lambda t: -t[0])
        ranked[n] = [shape for _, shape in scored]
    return ranked


def _direction_queues(
    shapes: list[tuple[int, ...]],
) -> dict[int, list[tuple[int, ...]]]:
    """Score-ordered shapes split by net contour sign (+1 rising, -1 falling, 0 flat)."""
    queues: dict[int, list[tuple[int, ...]]] = {1: [], -1: [], 0: []}
    for shape in shapes:
        net: int = shape[-1] - shape[0]
        queues[(net > 0) - (net < 0)].append(shape)
    return queues


def _next_shape(
    queues: dict[int, list[tuple[int, ...]]], prefer: int,
) -> tuple[int, ...] | None:
    """Pop the best remaining shape, preferring net direction *prefer*, falling back
    to the opposite, then flat."""
    for side in (prefer, -prefer, 0):
        if queues[side]:
            return queues[side].pop(0)
    return None


def head_pool(
    *, window: DurationWindow, start_degree: int, contour: str = "mixed",
    pool_size: int = KOPFMOTIV_MIN_POOL, rng: random.Random | None = None,
) -> list[Head]:
    """The head pool: the top *pool_size* shapes across the note-count band, each
    coupled to a km-template rhythm of its length. Shapes distinct by enumeration;
    every rhythm from the catalogue-window intersection; tied score bands drawn by
    *rng* (None = enumeration order, deterministic); per count the picks alternate
    net-ascending / net-descending."""
    assert 1 <= start_degree <= 7, f"start_degree {start_degree} outside [1,7]"
    assert pool_size >= 1, f"pool_size must be >= 1, got {pool_size}"
    rhythms: dict[int, list[tuple[Fraction, ...]]] = head_rhythms(window)
    counts: list[int] = sorted(rhythms)
    ranked: dict[int, list[tuple[int, ...]]] = _ranked_shapes_by_count(
        counts=counts, contour=contour, rng=rng,
    )
    queues: dict[int, dict[int, list[tuple[int, ...]]]] = {
        n: _direction_queues(ranked[n]) for n in counts
    }
    pool: list[Head] = []
    prefer: dict[int, int] = {n: 1 for n in counts}
    rhythm_ix: dict[int, int] = {n: 0 for n in counts}
    while len(pool) < pool_size:
        added: bool = False
        for n in counts:
            if len(pool) >= pool_size:
                break
            shape: tuple[int, ...] | None = _next_shape(queues[n], prefer[n])
            if shape is None:
                continue
            prefer[n] = -prefer[n]
            rhythm: tuple[Fraction, ...] = rhythms[n][rhythm_ix[n] % len(rhythms[n])]
            rhythm_ix[n] += 1
            degrees: tuple[int, ...] = tuple(
                ((start_degree - 1 + pl) % 7) + 1 for pl in shape
            )
            pool.append(Head(degrees=degrees, pitch_levels=shape, durations=rhythm))
            added = True
        if not added:
            break
    assert pool, "the head pool is empty -- no shape survived, which cannot happen"
    return pool
