"""The MIN lattice kind for panel_ceiling (doc SS2.1/SS2.5).

The value is a panel ceiling in ``N cup {unbounded}``; ``None`` denotes unbounded
(the root's ceiling). The meet is ``min`` -- a child may only LOWER the ceiling
(tightening continuity); raising it is a widening the fold rejects. A ceiling of
0 forbids every CONTRAST panel, which is how a continuous form (fugue,
through-composed) is typed continuous (the panel_ceiling<->CONTRAST-count wire,
SS2.5). The meet is never empty -- a numeric ceiling always exists.
"""

_UNBOUNDED = None


def meet(*, a: "int | None", b: "int | None") -> "int | None":
    """The lower ceiling; ``None`` (unbounded) loses to any finite ceiling."""
    finite: list[int] = [v for v in (a, b) if v is not _UNBOUNDED]
    return min(finite) if finite else _UNBOUNDED


def is_empty(*, value: "int | None") -> bool:
    """A ceiling is always inhabitable -- MIN never contradicts."""
    return False
