"""The journey -> per-bar progression adapter (v1 fill).

Falsifiable: the progression is exactly one diatonic degree (1-7) per journey bar, deterministic
in the rng, and each phase is walked in its own local key.
"""

import random
from pathlib import Path

from planner.journey_planner import plan_journey
from planner.journey_progression import journey_to_progression
from planner.journey_vocabulary import load_journey_vocabulary

_MINED: Path = (
    Path(__file__).resolve().parents[1] / "data" / "mined" / "preludes" / "prelude_journey.yaml"
)


def _journey(seed: int, home: str = "C"):
    return plan_journey(vocabulary=load_journey_vocabulary(_MINED), seed=seed, home_key=home)


def check_one_diatonic_degree_per_bar() -> None:
    j = _journey(1000)
    prog = journey_to_progression(journey=j, rng=random.Random(7))
    assert len(prog) == j.total_bars
    assert all(1 <= d <= 7 for d in prog), prog


def check_is_deterministic_in_the_rng() -> None:
    j = _journey(1000)
    a = journey_to_progression(journey=j, rng=random.Random(99))
    b = journey_to_progression(journey=j, rng=random.Random(99))
    assert a == b


def check_covers_every_phase_bar() -> None:
    # the concatenated per-phase walks must total the journey length exactly (the internal
    # asserts also guard this; assert it from the outside too).
    for seed in (1001, 1002, 1003):
        j = _journey(seed)
        prog = journey_to_progression(journey=j, rng=random.Random(seed))
        assert len(prog) == sum(p.bars for p in j.phases)
