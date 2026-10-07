"""Soft-knot window escalation shared by every episode solve site.

The escalation rationale is identical at all four call sites -- leader/
follower pair, joint-3 middle, reactive middle layer, and free tail: a
pinned conflict that a narrow soft window cannot dodge clears once the
window is wide enough, so widening (rather than relaxing a hard constraint)
is what keeps the realised surface clean (D008/D010).
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from typing import TypeVar

from common.constants import EPISODE_SOFT_KNOT_WINDOW
from episode.solver_types import SolverResult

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


def pair_priced(pair: tuple[SolverResult, SolverResult]) -> int:
    """The faults a pair solve's path PAYS for (`SolverResult.priced`, both voices carry the path's count): the
    *priced* reader every pair-solve escalation passes."""
    return pair[0].priced


def _solve_with_window_escalation(
    solve: Callable[[int], _EscalationT | None],
    priced: Callable[[_EscalationT], int] | None = None,
) -> tuple[_EscalationT, int] | None:
    """Run *solve* at each soft-knot window in turn (narrow to widest, the
    #0054 escalation), returning the first feasible result paired with the
    window that produced it, or None when every rung is infeasible.

    *priced* (a pair solve: `SolverResult.priced`) counts the WARNING-kind faults a
    result pays for instead of refusing (operator ruling 2026-10-07): a priced result
    does not end the escalation, a wider window may avoid them, and when every rung is
    priced the fewest wins, the narrowest on a tie -- the search's best-ranked result,
    never a refusal.

    The escalation rationale is identical at all four call sites - leader/
    follower pair, joint-3 middle, reactive middle layer, and free tail: a
    pinned conflict that a narrow soft window cannot dodge clears once the
    window is wide enough, so widening (rather than relaxing a hard
    constraint) is what keeps the realised surface clean (D008/D010). The
    returned window lets the caller emit its own widen trace; None lets the
    caller fall to its own guaranteed-feasible backstop (D015)."""
    def _found() -> Iterator[tuple[_EscalationT, int]]:
        for window in _SOFT_KNOT_WINDOWS:
            result: _EscalationT | None = solve(window)
            if result is not None:
                yield result, window

    return fewest_priced(_found(), priced=lambda found: 0 if priced is None else priced(found[0]))


def fewest_priced(candidates: Iterable[_EscalationT], priced: Callable[[_EscalationT], int]) -> _EscalationT | None:
    """The first of *candidates* pricing nothing -- read lazily, so a clean one ends the search where it stands --
    else the fewest-priced, the earliest on a tie; None when there is none. The one ranking every episode search out
    of budget returns by (operator ruling 2026-10-07): the soft-knot windows, the transform back-off, the certified
    carriers (`render_certified_rank.seat_or_miss`)."""
    best: tuple[int, _EscalationT] | None = None
    for candidate in candidates:
        hits: int = priced(candidate)
        if hits == 0:
            return candidate
        best = best if best is not None and best[0] <= hits else (hits, candidate)
    return None if best is None else best[1]
