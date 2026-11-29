"""tools/research/plan_census_seedset: census item (viii) -- the S1 seed set, chosen by plan property.

No compose. The plan's own properties are read off hand-built plans (dto_builders): a half-bar grid that splits
one spun bar and one pedal bar, a triple metre. The joined rows and the selection are exercised on hand-written
(iii) and (v) rows, the shapes `plan_census_solo` and `plan_census_trade` write. Falsifiers (E007): a population
where no remaining seed carries a required property is REFUSED naming the property; a built seed with no (iii)
or (v) row, a repeated seed, and a malformed registration block (a bool seed, a repeated base seed, a negative
minimum, an unknown fill, an unknown key) are each REFUSED.
"""
from __future__ import annotations

import dataclasses
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_census_seedset as ss  # noqa: E402
from nvoice_plan_read import DONE, STAGES, PlanRead  # noqa: E402
from common.domain import FigurationSpec, GestureCell  # noqa: E402
from common.testing.dto_builders import a_brief, a_figuration_spec, a_grid, a_plan, a_scoring, a_slot  # noqa: E402

GENRE = "fixture"
CELL = GestureCell(intervals=(2, -1), durations=(Fraction(1, 8),) * 3)
HALF = Fraction(1, 2)
# bar 1 one chord; bar 2 changes at the half (spun); bar 3 changes at the half (a pedal span, not counted); bar 4
SLOTS = (a_slot(start=Fraction(0), end=Fraction(1)), a_slot(start=Fraction(1), end=1 + HALF),
         a_slot(start=1 + HALF, end=Fraction(2), root_pc=7, chord_pcs=frozenset({7, 11, 2})),
         a_slot(start=Fraction(2), end=2 + HALF), a_slot(start=2 + HALF, end=Fraction(4)))
RULE = {"base": [1, 2, 3], "min_duple_half_bar": 1, "min_triple": 1, "min_solo": 1, "min_migration": 1,
        "fill": "lowest_seed"}


def _spans() -> list[FigurationSpec]:
    return [dataclasses.replace(a_figuration_spec(start_bar=1, bars=2), spun_cell=CELL),
            a_figuration_spec(start_bar=3, bars=2)]


def _read(*, metre: tuple[int, int] = (4, 4), rhythm: str = "half_bar", slots=SLOTS, stage: str = DONE) -> PlanRead:
    plan = a_plan(total_bars=4, entries=[], figurations=_spans(), harmonic_grid=a_grid(slots=slots))
    return PlanRead(genre=GENRE, seed=5, home_key=None, stage_reached=stage, refusal=None,
                    brief=a_brief(metre=metre, harmonic_rhythm=rhythm, home_key="G"), scoring=a_scoring(),
                    model=None, pair=None, plan=plan, trace=())


def _prop(seed: int, *, duple: bool = False, triple: bool = False) -> dict[str, object]:
    return {"genre": GENRE, "seed": seed, "key": "C", "metre": "3/4" if triple else "4/4",
            "harmonic_rhythm": "half_bar" if duple else "bar", "split_bars": 2 if duple else 0,
            "duple_half_bar": duple, "triple": triple}


def _solo(seed: int, drawn: bool) -> dict[str, object]:
    return {"genre": GENRE, "seed": seed, "solo_drawn": drawn}


def _trade(seed: int, flipped: list[int]) -> dict[str, object]:
    return {"genre": GENRE, "seed": seed, "migration": {"bar": None, "run": None, "in_swap_ground": None,
                                                        "flipped_bars": flipped}}


def _rows(spec: dict[int, tuple[bool, bool, bool, bool]]) -> list[dict[str, object]]:
    """seed -> (duple_half_bar, triple, solo, migration), joined as the CLI joins them."""
    return ss.seed_rows(props=[_prop(s, duple=d, triple=t) for s, (d, t, _o, _m) in spec.items()],
                        solo_rows=[_solo(s, o) for s, (_d, _t, o, _m) in spec.items()],
                        trade_rows=[_trade(s, [9] if m else []) for s, (_d, _t, _o, m) in spec.items()], genre=GENRE)


def _rule(**edit: object) -> ss.SeedSetRule:
    return ss.seed_set_rule({**RULE, **edit}, where="fixture")


# --- the plan's own properties ----------------------------------------------------------------------------------

def check_a_duple_half_bar_plan_counts_only_its_spun_split_bars() -> None:
    assert ss.measure(_read()) == [{"genre": GENRE, "seed": 5, "key": "G", "metre": "4/4", "harmonic_rhythm": "half_bar",
                                    "split_bars": 1, "duple_half_bar": True, "triple": False}]


def check_a_half_bar_plan_that_never_splits_is_not_duple_half_bar() -> None:
    whole = (a_slot(start=Fraction(0), end=Fraction(4)),)
    assert ss.measure(_read(slots=whole))[0]["duple_half_bar"] is False


def check_a_triple_metre_is_triple_and_never_duple_half_bar() -> None:
    row = ss.measure(_read(metre=(3, 4), rhythm="bar"))[0]
    assert (row["metre"], row["triple"], row["duple_half_bar"]) == ("3/4", True, False)
    assert ss.measure(_read(metre=(6, 8), rhythm="bar"))[0]["triple"] is False, "6/8 has a half bar"


def check_a_refused_plan_has_no_properties() -> None:
    assert ss.measure(_read(stage=STAGES[2])) == []


# --- the join -----------------------------------------------------------------------------------------------------

def check_the_join_reads_solo_drawn_and_the_flipped_bars() -> None:
    rows = _rows({2: (True, False, True, False), 1: (False, True, False, True)})
    assert [(r["seed"], r["solo"], r["migration"]) for r in rows] == [(1, False, True), (2, True, False)]
    assert "genre" not in rows[0] and rows[0]["triple"] is True


def check_a_built_seed_with_no_solo_or_trade_row_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"has no \['solo.yaml'\] row"):
        ss.seed_rows(props=[_prop(1)], solo_rows=[], trade_rows=[_trade(1, [])], genre=GENRE)
    with pytest.raises(AssertionError, match=r"has no \['trade_clock.yaml'\] row"):
        ss.seed_rows(props=[_prop(1)], solo_rows=[_solo(1, False)], trade_rows=[], genre=GENRE)


def check_a_repeated_seed_is_refused() -> None:
    with pytest.raises(AssertionError, match="two rows"):
        ss.seed_rows(props=[_prop(1)], solo_rows=[_solo(1, False), _solo(1, True)], trade_rows=[_trade(1, [])],
                     genre=GENRE)


# --- the selection --------------------------------------------------------------------------------------------------

BASE_WITHOUT_SOLO = {1: (True, False, False, True), 2: (False, True, False, False), 3: (False, True, False, False),
                     4: (False, True, False, False), 7: (False, False, True, False), 9: (False, False, True, True)}


def check_a_base_set_lacking_a_solo_gets_the_lowest_solo_seed() -> None:
    got = ss.seed_set(rows=_rows(BASE_WITHOUT_SOLO), rule=_rule(), genre=GENRE)
    assert got["chosen"] == [1, 2, 3, 7]
    assert got["added_for"] == {"duple_half_bar": [], "triple": [], "solo": [7], "migration": []}
    assert got["carried"] == {"duple_half_bar": 1, "triple": 2, "solo": 1, "migration": 1}
    assert got["refused_base"] == [] and got["rule"] == RULE
    yaml.safe_dump(got)


def check_a_base_set_that_already_qualifies_adds_nothing() -> None:
    got = ss.seed_set(rows=_rows(BASE_WITHOUT_SOLO), rule=_rule(base=[1, 2, 9]), genre=GENRE)
    assert got["chosen"] == [1, 2, 9] and all(not seeds for seeds in got["added_for"].values())


def check_a_minimum_of_two_adds_the_two_lowest_carriers() -> None:
    got = ss.seed_set(rows=_rows(BASE_WITHOUT_SOLO), rule=_rule(base=[1], min_triple=2), genre=GENRE)
    assert got["added_for"]["triple"] == [2, 3] and got["chosen"] == [1, 2, 3, 7]
    got = ss.seed_set(rows=_rows(BASE_WITHOUT_SOLO), rule=_rule(min_triple=3), genre=GENRE)
    assert got["added_for"]["triple"] == [4] and got["carried"]["triple"] == 3, "the base's two count toward three"


def check_a_refused_base_seed_stays_in_the_set_and_is_listed() -> None:
    rows = [r for r in _rows(BASE_WITHOUT_SOLO) if r["seed"] != 3]
    got = ss.seed_set(rows=rows, rule=_rule(), genre=GENRE)
    assert 3 in got["chosen"] and got["refused_base"] == [3]


def check_a_property_no_remaining_seed_carries_is_refused_naming_it() -> None:
    no_solo = {s: (d, t, False, m) for s, (d, t, _o, m) in BASE_WITHOUT_SOLO.items()}
    with pytest.raises(AssertionError, match="are solo; the registered rule asks 1"):
        ss.seed_set(rows=_rows(no_solo), rule=_rule(), genre=GENRE)
    with pytest.raises(AssertionError, match="are triple; the registered rule asks 9"):
        ss.seed_set(rows=_rows(BASE_WITHOUT_SOLO), rule=_rule(min_triple=9), genre=GENRE)


# --- the registration block -----------------------------------------------------------------------------------------

@pytest.mark.parametrize(("edit", "message"), [
    ({"base": [1, True]}, "distinct integers"),
    ({"base": [1, 1]}, "distinct integers"),
    ({"base": []}, "non-empty list"),
    ({"min_solo": -1}, "a count of seeds"),
    ({"min_solo": 1.0}, "must be an integer"),
    ({"fill": "highest_seed"}, "this tool implements"),
    ({"min_trill": 1}, r"unknown keys \['min_trill'\]"),
])
def check_a_malformed_rule_is_refused(edit: dict[str, object], message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        _rule(**edit)


def check_a_rule_missing_a_property_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"missing keys \['min_migration'\]"):
        ss.seed_set_rule({k: v for k, v in RULE.items() if k != "min_migration"}, where="fixture")
