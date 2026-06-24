"""Soft-knot window escalation shared by every episode solve site.

The escalation rationale is identical at all four call sites -- leader/
follower pair, joint-3 middle, reactive middle layer, and free tail: a
pinned conflict that a narrow soft window cannot dodge clears once the
window is wide enough, so widening (rather than relaxing a hard constraint)
is what keeps the realised surface clean (D008/D010).
"""
from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

from common.constants import EPISODE_SOFT_KNOT_WINDOW

# Widest soft-knot window the escalation tries before giving up: a full
# diatonic octave (7 steps). At this width a soft last/interior knot can
# reach any degree, so a clean realised surface against the pinned context
# always exists if one exists at all. Module-private: this is the terminal
# rung of every episode soft-window escalation and is meaningless outside it.
_FULL_OCTAVE_KNOT_WINDOW: int = 7

# The soft-knot windows the escalation walks, narrow to widest (#0054): the
# skeleton-exact default, twice it, then the full octave. Shared by every
# escalation caller so the rungs never drift apart.
_SOFT_KNOT_WINDOWS: tuple[int, ...] = (
    EPISODE_SOFT_KNOT_WINDOW,
    EPISODE_SOFT_KNOT_WINDOW * 2,
    _FULL_OCTAVE_KNOT_WINDOW,
)

_EscalationT = TypeVar("_EscalationT")


def _solve_with_window_escalation(
    solve: Callable[[int], _EscalationT | None],
) -> tuple[_EscalationT, int] | None:
    """Run *solve* at each soft-knot window in turn (narrow to widest, the
    #0054 escalation), returning the first feasible result paired with the
    window that produced it, or None when every rung is infeasible.

    The escalation rationale is identical at all four call sites - leader/
    follower pair, joint-3 middle, reactive middle layer, and free tail: a
    pinned conflict that a narrow soft window cannot dodge clears once the
    window is wide enough, so widening (rather than relaxing a hard
    constraint) is what keeps the realised surface clean (D008/D010). The
    returned window lets the caller emit its own widen trace; None lets the
    caller fall to its own guaranteed-feasible backstop (D015)."""
    for window in _SOFT_KNOT_WINDOWS:
        result: _EscalationT | None = solve(window)
        if result is not None:
            return result, window
    return None
