"""The v1 journey planner: composes a validated HarmonicJourney from the mined vocabulary.

Falsifiable: every composed journey passes validate_journey (opens/closes home, contiguous);
the same seed is reproducible; different seeds vary; a minor home opens and closes on its minor
tonic.
"""

from pathlib import Path

from planner.journey_plan import validate_journey
from planner.journey_planner import _apportion, plan_journey
from planner.journey_vocabulary import load_journey_vocabulary

_MINED: Path = (
    Path(__file__).resolve().parents[1] / "data" / "mined" / "preludes" / "prelude_journey.yaml"
)


def _vocab():
    return load_journey_vocabulary(_MINED)


def check_composes_a_valid_journey_in_c() -> None:
    v = _vocab()
    j = plan_journey(vocabulary=v, seed=1000, home_key="C")
    validate_journey(j)                                  # opens/closes on C I, contiguous tiling
    assert j.home_key == "C"
    assert 3 <= len(j.phases) <= 9
    assert j.phases[0].start_bar == 1
    assert j.phases[-1].end_bar == j.total_bars


def check_is_deterministic_in_the_seed() -> None:
    v = _vocab()
    a = plan_journey(vocabulary=v, seed=42, home_key="C")
    b = plan_journey(vocabulary=v, seed=42, home_key="C")
    assert a == b


def check_seeds_vary_the_journey() -> None:
    v = _vocab()
    journeys = {
        tuple((p.goal.key, p.goal.degree, p.bars) for p in plan_journey(
            vocabulary=v, seed=s, home_key="C").phases)
        for s in range(20)
    }
    assert len(journeys) > 1, "the planner produced the same journey for every seed"


def check_minor_home_opens_and_closes_on_its_tonic() -> None:
    v = _vocab()
    j = plan_journey(vocabulary=v, seed=7, home_key="Am")
    validate_journey(j)
    assert j.phases[0].goal.key == "Am" and j.phases[0].goal.degree == 1
    assert j.phases[-1].goal.key == "Am" and j.phases[-1].goal.degree == 1


def check_alphabet_mode_visits_varied_areas() -> None:
    v = _vocab()
    keys_seen: set = set()
    for s in range(30):
        j = plan_journey(vocabulary=v, seed=s, home_key="C", mode="alphabet")
        validate_journey(j)
        keys_seen |= {p.goal.key for p in j.phases if p.goal.tonicises}
    # the alphabet mode reaches beyond the dominant G -- vi(Am), IV(F), ii(Dm), iii(Em)
    assert keys_seen & {"Am", "F", "Dm", "Em"}, keys_seen
    assert len(keys_seen) >= 3, f"alphabet mode not varied enough: {keys_seen}"


def check_alphabet_mode_is_deterministic() -> None:
    v = _vocab()
    a = plan_journey(vocabulary=v, seed=5, home_key="C", mode="alphabet")
    b = plan_journey(vocabulary=v, seed=5, home_key="C", mode="alphabet")
    assert a == b


def check_unknown_mode_is_rejected() -> None:
    import pytest
    with pytest.raises(AssertionError, match="unknown journey mode"):
        plan_journey(vocabulary=_vocab(), seed=1, home_key="C", mode="zigzag")


def check_apportion_sums_exactly_with_min_one() -> None:
    cases = [
        (9, [0.44, 0.26, 0.16, 0.10]),      # comfortable
        (4, [0.44, 0.26, 0.16, 0.10]),      # total == n: every part exactly 1
        (30, [0.44, 0.44, 0.44]),           # equal weights
        (5, [0.9, 0.05, 0.05, 0.05, 0.05]),  # heavy skew + floors overshoot -> must trim
    ]
    for total, weights in cases:
        parts = _apportion(total=total, weights=weights)
        assert sum(parts) == total, (total, weights, parts)
        assert len(parts) == len(weights)
        assert all(p >= 1 for p in parts), (total, weights, parts)


def check_interior_areas_tonicise_and_endpoints_do_not() -> None:
    v = _vocab()
    j = plan_journey(vocabulary=v, seed=3, home_key="C")
    assert j.phases[0].goal.tonicises is False
    assert j.phases[-1].goal.tonicises is False
    # a journey longer than the minimal I->V->I has at least one tonicising interior area
    if len(j.phases) > 2:
        assert any(p.goal.tonicises for p in j.phases[1:-1])
