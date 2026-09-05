# Duration convention: whole-note units.

"""LAZY best-first ordering of one span's candidates, in the exact order the full sort produced.

The Stage-2 domain sorted every candidate by its true cost, which meant minting every candidate's
images and measuring its soft counts against the fixed notes -- one to three thousand candidates per
node, of which the depth-first search almost always takes the FIRST. Measured, that is ~0.9 s at a
78-cell vocabulary and ~4.6 s at a 130-cell one, against the ~100 ms the design assumed.

The cost has one expensive term and two cheap ones:

    cost = w_clash * (soft_clashes + unisons) + w_arch * seat_distance + w_fidelity * (0 | 1)

Only the first needs the images. The other two are a LOWER BOUND, because soft counts are never
negative and `w_clash` never is either. So a candidate can sit in a heap under its bound until the
bound alone puts it at the front, and only then be evaluated.

**The order is identical, not merely similar.** When an EVALUATED entry surfaces, every entry still
in the heap has a key at or above it, and an unevaluated one's true cost is at or above its own
bound -- so the surfaced entry is the exact minimum of the total order `(cost, name, step)`, ties
and all. That is what makes this a determinism change and not a musical one: every genre's `.note`
is byte-identical afterwards, which is how it is verified.
"""

import heapq
from typing import Callable, Iterator, TypeVar

_P = TypeVar("_P")


def ordered_candidates(
    *, entries: list[tuple[float, str, int, _P]],
    evaluate: Callable[[_P], tuple[float, list]],
) -> Iterator[tuple[float, _P, list]]:
    """Yield `(cost, payload, evaluated)` in ascending `(cost, name, step)`, evaluating lazily.

    `entries` are `(lower_bound, name, step, payload)`; `evaluate` returns `(cost, evaluated)` and
    must never return a cost below the bound it was queued under, or the order is not the sort's.
    `(name, step)` identifies a candidate uniquely, so the heap key never compares a payload.
    """
    heap: list[tuple[float, str, int]] = [(lb, name, step) for lb, name, step, _p in entries]
    payloads: dict[tuple[str, int], _P] = {(name, step): p for _lb, name, step, p in entries}
    assert len(payloads) == len(entries), (
        f"{len(entries) - len(payloads)} of {len(entries)} candidates share a (name, step); the "
        f"heap key would then yield one of them twice and drop the other -- name the candidates so "
        f"the pair identifies one")
    heapq.heapify(heap)
    done: dict[tuple[str, int], list] = {}
    while heap:
        value, name, step = heapq.heappop(heap)
        key = (name, step)
        if key in done:
            yield value, payloads[key], done[key]
            continue
        cost, evaluated = evaluate(payloads[key])
        assert cost >= value, (
            f"candidate {name!r} step {step:+d} evaluated to {cost}, below the bound {value} it was "
            f"queued under; the bound must never exceed the true cost or this ordering is not the "
            f"sort's -- fix the bound, not this assert"
        )
        done[key] = evaluated
        heapq.heappush(heap, (cost, name, step))
