"""The OTHER staff around an onset, for the onset context (`analysis.pattern.pattern_context`, W4-01 Part B): what
it does at the tick (strikes a single, a chord, holds, or is silent), how many onsets it strikes inside this onset's
span, and whether its last onset before the tick was a chord. Split from `pattern_context` (M008)."""
from __future__ import annotations

from bisect import bisect_left, bisect_right

from analysis.pattern.pattern_points import Onset

_RUN: tuple[float, ...] = (0.5, 1.5)
_RUN_NAMES: tuple[str, ...] = ("0", "1", "2+")


def other_staff(found: tuple[Onset, ...], others: list[int], on: Onset, span: int) -> dict[str, str]:
    """The other staff around this onset: what it does at the tick, how many onsets it strikes inside the span,
    whether its last onset before the tick was a chord."""
    ticks: list[int] = [found[x].tick for x in others]
    j: int = bisect_left(ticks, on.tick)
    at: Onset | None = found[others[j]] if j < len(ticks) and ticks[j] == on.tick else None
    before: Onset | None = found[others[j - 1]] if j else None
    if at is not None:
        now = "chord" if at.chord else "single"
    else:
        now = "hold" if before is not None and max(before.releases) > on.tick else "silent"
    inside: int = bisect_left(ticks, on.tick + span) - bisect_right(ticks, on.tick)
    return {"other_now": now, "other_run": _RUN_NAMES[bisect_right(_RUN, inside)],
            "other_prev": str(bool(before and before.chord))}
