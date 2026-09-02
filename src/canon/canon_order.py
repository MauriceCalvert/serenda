# Placement order for the canon solver (spec section 5).

"""The order the solver places spans in (design section 4.2). Any total order is COMPLETE
(the later-placed of two constrained notes carries the check), so order sets only search
efficiency: index order when no image reverses, outside-in when one does (a reverse image
of span i meets the direct note near span n-1-i, so pairing them keeps the deferred
constraint shallow). Pure.
"""

from common.domain_canon import CanonSpec


def _outside_in(n: int) -> tuple[int, ...]:
    out: list[int] = []
    lo, hi = 0, n - 1
    while lo <= hi:
        out.append(lo)
        if hi != lo:
            out.append(hi)
        lo, hi = lo + 1, hi - 1
    return tuple(out)


def placement_order(*, spec: CanonSpec, span_count: int) -> tuple[int, ...]:
    """A permutation of `range(span_count)`: index order unless an image reverses, then
    outside-in."""
    has_reverse = any(
        v.map is not None and v.map.reverse for v in spec.voices if v.kind == "image")
    order = _outside_in(span_count) if has_reverse else tuple(range(span_count))
    assert sorted(order) == list(range(span_count)), (
        f"placement order must be a permutation of 0..{span_count - 1}, got {order}")
    return order
