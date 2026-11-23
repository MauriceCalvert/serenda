"""Contour addressing for a compact, complete pedal arch."""

from functools import lru_cache


@lru_cache(maxsize=16)
def _turns(top: int) -> tuple[int, ...]:
    """Alternate an articulated descent and an articulated ascent through the same rungs."""
    return (*range(top - 2, -1, -1), top, *range(top - 1, -1, -1), *range(2, top + 1))


def compact_arch_rung(*, index: int, top: int, leads_down: bool) -> int:
    """An opening climb, then alternating turns whose shortest cycle is eight attacks."""
    turns = _turns(top)
    rung = index if index <= top else turns[(index - top - 1) % len(turns)]  # lawcheck: L028 rung index wraps a turn cycle
    return top - rung if leads_down else rung


def compact_climb_rung(*, index: int, climb: int, top: int) -> int:
    """The same long turn cycle phased to reach the summit at the end of the climb."""
    turns = _turns(top)
    return turns[(index - climb) % len(turns)]  # lawcheck: L028 rung index wraps a turn cycle
