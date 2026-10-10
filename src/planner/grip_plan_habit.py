"""A drawn grip walk's HABIT, as the grip plan records and traces it (`planner.grip_plan`): the drawn row's stay and
enter, its stationary rate, and what the walk made of it -- chain bars, onsets, passages, redraws, the passage cap.
Split from `planner.grip_plan` (M008).
"""
from __future__ import annotations

from common.domain_grip_plan import GripHabit
from planner.grip_plan_load import GripRow


def rate(row: GripRow) -> float:
    """The row's stationary grip-bar share on its chain: enter / (1 - stay + enter)."""
    stay, enter = row.stay.p, row.enter.p
    return enter / (1 - stay + enter) if enter else 0.0


def passages(gripped: list[tuple[int, ...]], bars: list[int]) -> int:
    on: list[bool] = [bool(gripped[b]) for b in bars]
    return sum(1 for i, g in enumerate(on) if g and (i == 0 or not on[i - 1]))


def habit(*, row: GripRow, gripped: list[tuple[int, ...]], chain_bars: list[int], redraws: int, longest: int | None,
           capped: int) -> GripHabit:
    return GripHabit(stay=row.stay.p, enter=row.enter.p, rate=rate(row), chain_bars=len(chain_bars),
                     onsets=sum(len(g) for g in gripped), passages=passages(gripped, chain_bars), redraws=redraws,
                     longest=longest, capped=capped)
