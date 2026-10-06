"""The turns of the free lines' paths (docs/Tier3_Design/toccata.md S6d.6): how a path spends the notes it has
over its distance -- out and back in unequal turns, a skip fixing an odd parity. Split out of `realizer.step_paths`
at the M008 gate.
"""
from __future__ import annotations



_SKIP: int = 2                       # a third: the one widened move that fixes a path's parity


# The furthest a turn wanders from the path before coming back: a fifth, the reach of the witnesses' own turning
# figures (910 b1: up a sixth and back; 911 b5-6: turns inside a fourth).
TURN_REACH: int = 4


def turn_sizes(wander: int) -> list[int]:
    """*wander* split into turns of at most TURN_REACH, largest first and counting down (4, 3, 2, 1, 4, ...), so no
    two turns in a row are the same size; a remainder that would equal the turn before it joins that turn."""
    sizes: list[int] = []
    size: int = TURN_REACH
    while sum(sizes) < wander:
        take: int = min(size, wander - sum(sizes))
        if sizes and take == sizes[-1]:
            sizes[-1] += take
        else:
            sizes.append(take)
        size = size - 1 if size > 1 else TURN_REACH
    i: int = len(sizes) - 1
    while i > 0:                                # a merge can still meet its neighbour: shift one step back
        if sizes[i] == sizes[i - 1]:
            sizes[i - 1] += 1
            sizes[i] -= 1
            if not sizes[i]:
                sizes.pop(i)
            i = len(sizes) - 1
            continue
        i -= 1
    return sizes


def turns(*, wander: int, toward: int) -> list[int]:
    """*wander* steps away from the target and as many back, in unequal turns (`turn_sizes`)."""
    return [m for size in turn_sizes(wander) for m in [-toward] * size + [toward] * size]


def with_skip(moves: list[int]) -> list[int]:
    """*moves* with its first two equal adjacent unit moves merged into one skip of a third (one move fewer)."""
    i: int = next(i for i in range(len(moves) - 1) if moves[i] == moves[i + 1])
    return moves[:i] + [moves[i] * _SKIP] + moves[i + 2:]
