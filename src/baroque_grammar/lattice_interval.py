"""The INTERVAL (closed-integer-interval intersection) lattice kind (doc SS2.2).

Values are ``(lo, hi)`` integer pairs denoting the inclusive range ``lo..hi``;
the meet raises the floor and lowers the ceiling; a child narrows by shrinking
the span. Powers voices, register and length_band. Order: a contained interval
is more-restrictive. An inverted result (``lo > hi``) is empty -- no integer
satisfies both operands.
"""


def meet(*, a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    """The tightest interval inside both: ``(max los, min his)``."""
    return (max(a[0], b[0]), min(a[1], b[1]))


def is_empty(*, value: tuple[int, int]) -> bool:
    """``lo > hi`` -- the two operands share no integer."""
    return value[0] > value[1]
