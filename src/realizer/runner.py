"""Execute a continuous runner across a fixed-key span with any planned support."""

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid
from common.domain_support import SupportPlan
from playability.playability_hand_reach import ReachBody
from realizer.support_beats import BeatRequest, Line
from realizer.support_beats_search import plan_beats
from realizer.support_runner import runner_onsets
from theory.grid_harmony import slot_at
from theory.metre import bar_length, beat_length


@dataclass(frozen=True)
class RunnerSpan:
    plan: SupportPlan
    grid: HarmonicGrid
    start: Fraction
    metre: tuple[int, int]
    lead: int
    compass: tuple[int, int]
    ceiling: int
    support: dict[int, Line]
    reach: ReachBody | None = None


def realize_runner(*, span: RunnerSpan) -> list[tuple[Fraction, Fraction, int, int]]:
    plan = span.plan
    slots = tuple(slot_at(grid=span.grid, onset=strike.onset) for strike in plan.strikes)
    key = slots[0].local_key
    assert all(slot.local_key == key for slot in slots), "a runner span needs a single diatonic frame"
    assert span.lead not in span.support, "the runner cannot accompany itself"
    bar = bar_length(metre=span.metre)
    return plan_beats(BeatRequest(
        plan=plan, slots=slots, notes=tuple(runner_onsets(plan=plan, start=span.start, bar=bar)),
        windows=tuple(plan.window(k=k, hand=span.compass, ceiling=span.compass[1])
                      for k in range(len(slots))),
        soft_ceiling=span.ceiling, support=span.support, part=span.lead, key=key,
        body=span.reach, metre=span.metre, beat=beat_length(metre=span.metre)))
