"""planner.binary_phrases + binary_phrases_load: the phrase plan's interior closes drawn and validated
(scarlatti_phrase_design.md S2.1, P1)."""
import copy

import pytest

from planner.binary_phrases import MIN_PHRASE_BARS, plan_phrases
from planner.binary_phrases_load import load_binary_phrases, parse_binary_phrases

_STAMP: dict = {"schema": "canonical", "db_label": "scarlatti.db", "derivations": ["load@2.4.0@2026-10-08T22:55:43"]}
_RAW: dict = {
    "corpus_stamp": _STAMP, "population": 4, "gaps": [1, 2, 3, 4, 4, 5, 6, 8, 13],
    "interior": {"first": {"HC": 2, "PAC": 1, "IAC": 2, "DC": 0}, "middle": {"HC": 3, "PAC": 1, "IAC": 1, "DC": 0},
                 "last": {"HC": 1, "PAC": 3, "IAC": 0, "DC": 1}},
}


def _table(**changes: object):
    raw = copy.deepcopy(_RAW)
    raw.update(changes)
    return parse_binary_phrases(raw=raw, source="fixture")


def _phrases(closes, first: int, resolution: int) -> list[int]:
    bars = [first - 1, *(c.bar for c in closes if first <= c.bar <= resolution), resolution]
    return [b - a for a, b in zip(bars, bars[1:])]


def check_every_phrase_holds_music_before_its_close() -> None:
    """Every interior close resolves MIN_PHRASE_BARS or more after the previous boundary and leaves the structural
    stamp a phrase of its own: no close on a half's first bar, none abutting a stamp, never two in one bar."""
    halves = ((1, 24, 24), (25, 47, 48))
    for seed in range(1, 60):
        closes = plan_phrases(table=_table(), halves=halves, seed=seed)
        for first, stamp, resolution in halves:
            inside = [c.bar for c in closes if first <= c.bar <= resolution]
            assert all(b <= stamp - MIN_PHRASE_BARS for b in inside), (seed, inside)
            assert all(g >= MIN_PHRASE_BARS for g in _phrases(closes, first, resolution)[:-1]), (seed, inside)


def check_the_plan_closes_about_as_often_as_the_sample_says() -> None:
    """MUST REJECT the overshoot stop (the first build: one long gap ended the half, C/1 drew 2 closes in 50 bars).
    Over a sample of median 4.5, a 47-bar body averages several closes per half."""
    counts = [len(plan_phrases(table=_table(), halves=((1, 24, 24), (25, 47, 48)), seed=s)) for s in range(1, 60)]
    assert sum(counts) / len(counts) >= 6, counts


def check_the_remainder_ends_a_half() -> None:
    """A sample of one gap tiles a half whose length it divides: closes every 5 bars, the remainder the last phrase."""
    closes = plan_phrases(table=_table(gaps=[5]), halves=((1, 15, 15),), seed=3)
    assert [c.bar for c in closes] == [5, 10]


def check_a_half_too_short_for_a_phrase_gets_no_close() -> None:
    assert plan_phrases(table=_table(gaps=[4, 5]), halves=((1, 4, 4),), seed=1) == ()


def check_the_type_follows_the_third_of_the_half() -> None:
    """A table whose first third measured only half closes and whose last only deceptive ones draws exactly that;
    every type the table offers is drawn somewhere."""
    table = _table(interior={"first": {"HC": 5, "PAC": 0, "IAC": 0, "DC": 0},
                             "middle": {"HC": 0, "PAC": 1, "IAC": 1, "DC": 0},
                             "last": {"HC": 0, "PAC": 0, "IAC": 0, "DC": 5}})
    seen: set[str] = set()
    for seed in range(1, 40):
        for c in plan_phrases(table=table, halves=((1, 30, 30),), seed=seed):
            third = min(2, 3 * (c.bar - 1) // 29)
            assert c.kind in {0: {"HC"}, 1: {"PAC", "IAC"}, 2: {"DC"}}[third], (seed, c)
            seen.add(c.kind)
    assert seen == {"HC", "PAC", "IAC", "DC"}


def check_the_plan_is_a_pure_function_of_its_inputs() -> None:
    a = plan_phrases(table=_table(), halves=((1, 24, 24), (25, 47, 48)), seed=9)
    assert a == plan_phrases(table=_table(), halves=((1, 24, 24), (25, 47, 48)), seed=9)


def check_a_half_with_no_bar_of_music_is_refused() -> None:
    with pytest.raises(AssertionError, match="holds no bar of music"):
        plan_phrases(table=_table(), halves=((10, 10, 10),), seed=1)


@pytest.mark.parametrize("mutate, match", [
    (lambda r: r.pop("population"), "population"),
    (lambda r: r.update(gaps=[3, 2, 5]), "ascend"),
    (lambda r: r.update(gaps=[]), "non-empty"),
    (lambda r: r.update(gaps=[2, -1]), "-1"),
    (lambda r: r["interior"].pop("last"), "last"),
    (lambda r: r["interior"].update(first={"HC": 0, "PAC": 0, "IAC": 0, "DC": 0}), "no interior close"),
    (lambda r: r["interior"].update(first={"HC": 1, "PAC": 1, "IAC": 1}), "DC"),
    (lambda r: r["interior"].update(first={"HC": 1, "PAC": 1, "IAC": 1, "DC": 0, "EC": 1}), "EC"),
])
def check_the_loader_refuses_a_faulty_table(mutate, match) -> None:
    raw = copy.deepcopy(_RAW)
    mutate(raw)
    with pytest.raises(AssertionError, match=match):
        parse_binary_phrases(raw=raw, source="fixture")


def check_a_sample_with_no_phrase_length_is_refused() -> None:
    with pytest.raises(AssertionError, match="no phrase of"):
        plan_phrases(table=_table(gaps=[0, 1, 1]), halves=((1, 24, 24),), seed=1)


@pytest.mark.parametrize("name", ["../inventions", "a/b", "a\\b", ".", ".."])
def check_a_slice_name_that_is_a_path_is_refused(name: str) -> None:
    with pytest.raises(AssertionError, match="one slice folder"):
        load_binary_phrases(slice_name=name)


def check_the_mined_table_loads() -> None:
    table = load_binary_phrases(slice_name="scarlatti_binary")
    last = dict(table.interior["last"])
    assert len(table.gaps) > 500 and last["PAC"] > last["HC"]
