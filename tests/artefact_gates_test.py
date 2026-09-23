"""The two shared artefact gates (common/artefact_gates.py, A007: one home; prelude_voices.md S10 S1.0 C4).

`exact_keys` is the key gate every hand-written or mined YAML artefact passes on load: a mapping carries
every required key and nothing outside required | optional. `assert_population_floor` is the hull floor:
a population under `HULL_MIN_POPULATION` is refused unless a `floor_exception` ruling is stamped.

Every accept is paired with a MUST-REJECT fixture that breaks exactly one rule (E007), matched on the
refusal's message so a different assert firing cannot pass the check.
"""
import re

import pytest

from common.artefact_gates import assert_population_floor, exact_keys
from common.constants import HULL_MIN_POPULATION

_SOURCE: str = "fixture.yaml"
_KEYS: frozenset[str] = frozenset({"a", "b"})
_OPTIONAL: frozenset[str] = frozenset({"c"})
_RULING: str = "operator ruling: under-floor population accepted for this slice"


# ---- exact_keys: accepts ---------------------------------------------------------------------------

def check_exact_keys_accepts_the_exact_keys_and_returns_the_mapping() -> None:
    raw: dict = {"a": 1, "b": 2}
    assert exact_keys(raw=raw, keys=_KEYS, source=_SOURCE) is raw


def check_exact_keys_accepts_an_optional_key_present_or_absent() -> None:
    present: dict = {"a": 1, "b": 2, "c": 3}
    absent: dict = {"a": 1, "b": 2}
    assert exact_keys(raw=present, keys=_KEYS, source=_SOURCE, optional=_OPTIONAL) is present
    assert exact_keys(raw=absent, keys=_KEYS, source=_SOURCE, optional=_OPTIONAL) is absent


# ---- exact_keys: MUST-REJECT -----------------------------------------------------------------------

def check_exact_keys_rejects_a_missing_key() -> None:
    with pytest.raises(AssertionError, match=re.escape(f"{_SOURCE}: keys ['a'] != required ['a', 'b']")):
        exact_keys(raw={"a": 1}, keys=_KEYS, source=_SOURCE)


def check_exact_keys_rejects_a_missing_required_key_even_when_the_optional_one_is_present() -> None:
    """An optional key never stands in for a required one."""
    with pytest.raises(AssertionError, match=re.escape(
            f"{_SOURCE}: keys ['a', 'c'] != required ['a', 'b'] (optional ['c'])")):
        exact_keys(raw={"a": 1, "c": 3}, keys=_KEYS, source=_SOURCE, optional=_OPTIONAL)


def check_exact_keys_rejects_an_extra_key() -> None:
    with pytest.raises(AssertionError, match=re.escape(f"{_SOURCE}: keys ['a', 'b', 'x'] != required ['a', 'b']")):
        exact_keys(raw={"a": 1, "b": 2, "x": 0}, keys=_KEYS, source=_SOURCE)


def check_exact_keys_rejects_an_extra_key_outside_the_optional_set() -> None:
    with pytest.raises(AssertionError, match=re.escape(
            f"{_SOURCE}: keys ['a', 'b', 'x'] != required ['a', 'b'] (optional ['c'])")):
        exact_keys(raw={"a": 1, "b": 2, "x": 0}, keys=_KEYS, source=_SOURCE, optional=_OPTIONAL)


@pytest.mark.parametrize("raw, kind", [
    ([("a", 1), ("b", 2)], "list"),
    (None, "NoneType"),             # an empty YAML document
    ("a: 1", "str"),
])
def check_exact_keys_rejects_a_non_mapping(raw: object, kind: str) -> None:
    with pytest.raises(AssertionError, match=re.escape(f"{_SOURCE}: expected a mapping, got {kind}")):
        exact_keys(raw=raw, keys=_KEYS, source=_SOURCE)


# ---- assert_population_floor -----------------------------------------------------------------------

@pytest.mark.parametrize("population", [HULL_MIN_POPULATION, HULL_MIN_POPULATION + 1])
def check_population_floor_accepts_the_floor_and_above_without_a_ruling(population: int) -> None:
    assert_population_floor(population=population, floor_exception=None, source=_SOURCE)


def check_population_floor_accepts_an_under_floor_population_with_a_floor_exception() -> None:
    assert_population_floor(population=HULL_MIN_POPULATION - 1, floor_exception=_RULING, source=_SOURCE)


def _floor_refusal(population: int) -> str:
    return re.escape(f"{_SOURCE}: population {population} < HULL_MIN_POPULATION {HULL_MIN_POPULATION} and no "
                     f"floor_exception ruling stamped")


@pytest.mark.parametrize("population", [HULL_MIN_POPULATION - 1, 0])
def check_population_floor_rejects_an_under_floor_population_without_a_floor_exception(population: int) -> None:
    with pytest.raises(AssertionError, match=_floor_refusal(population)):
        assert_population_floor(population=population, floor_exception=None, source=_SOURCE)


def check_population_floor_rejects_an_empty_floor_exception() -> None:
    """An empty stamp is no ruling: the gate reads the ruling's text, not the key's presence."""
    with pytest.raises(AssertionError, match=_floor_refusal(HULL_MIN_POPULATION - 1)):
        assert_population_floor(population=HULL_MIN_POPULATION - 1, floor_exception="", source=_SOURCE)
