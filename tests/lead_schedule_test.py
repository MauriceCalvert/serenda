"""Phase 4 — the first-class, seed-varied LeadSchedule.

round_robin must reproduce the historical fixed alternation exactly (so a
genre on the default is byte-identical); woven must be seed-varied,
balanced (every voice still leads), and deterministic per seed (A005).
"""

import random

from common.domain import LeadSchedule
from planner.entry_planner import plan_lead_schedule


def check_round_robin_reproduces_the_old_fixed_alternation() -> None:
    # The pre-Phase-4 lead was entry_voice_order[dev_index % voice_count];
    # round_robin must match it index-for-index, or the corpus shifts.
    order = [0, 1, 2]
    sched = plan_lead_schedule(
        voice_count=3, entry_voice_order=order,
        strategy="round_robin", rng=None,
    )
    for i in range(12):
        assert sched.lead_for(i) == order[i % 3], i


def check_woven_is_a_balanced_permutation_of_the_voices() -> None:
    sched = plan_lead_schedule(
        voice_count=3, entry_voice_order=[0, 1, 2],
        strategy="woven", rng=random.Random(42),
    )
    # Every voice leads exactly once per cycle — balanced, not biased.
    assert sorted(sched.order) == [0, 1, 2], sched.order


def check_woven_is_deterministic_per_seed() -> None:
    a = plan_lead_schedule(
        voice_count=3, entry_voice_order=[0, 1, 2],
        strategy="woven", rng=random.Random(7),
    )
    b = plan_lead_schedule(
        voice_count=3, entry_voice_order=[0, 1, 2],
        strategy="woven", rng=random.Random(7),
    )
    assert a.order == b.order


def check_woven_actually_varies_from_the_fixed_cycle() -> None:
    # The point of Phase 4: not mechanical alternation. At least one seed
    # must yield a lead order different from the fixed ascending cycle.
    # Falsifiable: a woven that just returned entry_voice_order would fail.
    fixed = (0, 1, 2)
    varied = {
        plan_lead_schedule(
            voice_count=3, entry_voice_order=[0, 1, 2],
            strategy="woven", rng=random.Random(s),
        ).order
        for s in range(20)
    }
    assert any(o != fixed for o in varied), varied


def check_lead_for_wraps_by_index() -> None:
    sched = LeadSchedule(strategy="woven", order=(2, 0, 1))
    assert [sched.lead_for(i) for i in range(4)] == [2, 0, 1, 2]
