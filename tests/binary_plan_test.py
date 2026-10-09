"""planner.binary_plan + binary_plan_load: the measured binary plan drawn and validated (scarlatti_genre.md S4 G1)."""
import copy

import pytest

from common.constants_cadence import CADENCE_SLOT_DOUBLE_BAR, CADENCE_SLOT_PHRASE_ANTECEDENT
from planner.binary_plan import medial_key, plan_binary
from planner.binary_plan_load import load_binary_plan, parse_binary_plan

_STAMP: dict = {"schema": "canonical", "db_label": "scarlatti.db", "derivations": ["load@2.4.0@2026-10-08T22:55:43"]}
_RAW: dict = {
    "corpus_stamp": _STAMP, "population": 3, "first_half": [0.45, 0.48, 0.52],
    "modes": {
        "major": {"settle": [0.25, 0.33, 0.4], "regain": [0.3, 0.4], "medials": {"V": {"n": 3, "reopens": 2}}},
        "minor": {"settle": [0.3, 0.4], "regain": [0.35], "medials": {
            "bIII": {"n": 2, "reopens": 2}, "half": {"n": 1, "reopens": 0}, "home": {"n": 5, "reopens": 0}}},
    },
}


def _table(**changes: object):
    raw = copy.deepcopy(_RAW)
    raw.update(changes)
    return parse_binary_plan(raw=raw, source="fixture")


def check_medials_name_their_keys() -> None:
    assert medial_key(home_key="C", medial="V") == "G"
    assert medial_key(home_key="Am", medial="v") == "Em"
    assert medial_key(home_key="Am", medial="bIII") == "C"
    assert medial_key(home_key="Dm", medial="half") == "Dm"


def check_a_major_plan_modulates_and_returns_inside_its_halves() -> None:
    for seed in range(1, 40):
        plan = plan_binary(table=_table(), home_key="C", piece_bars=60, final_start=59, medial_span_max=2, seed=seed)
        assert plan.medial == "V" and plan.medial_key == "G" and plan.medial_slot == CADENCE_SLOT_DOUBLE_BAR
        (one, home), (settle, away), (back, home2) = plan.key_journey
        assert (one, home, away, home2) == (1, "C", "G", "C")
        assert 2 <= settle <= plan.double_bar - 1, "the medial cadence must sound inside the medial key"
        assert plan.double_bar < back <= 59, "home is regained after the double bar and by the final close"


def check_the_plan_is_a_pure_function_of_its_inputs() -> None:
    a = plan_binary(table=_table(), home_key="Am", piece_bars=50, final_start=49, medial_span_max=2, seed=7)
    b = plan_binary(table=_table(), home_key="Am", piece_bars=50, final_start=49, medial_span_max=2, seed=7)
    assert a == b


def check_home_is_never_drawn_and_a_half_close_stays_home() -> None:
    """MUST REJECT `home` as a medial (5 of 8 minor rows here): a first half that closes on its own tonic has no medial."""
    drawn = {plan_binary(table=_table(), home_key="Am", piece_bars=50, final_start=49, medial_span_max=2,
                         seed=s).medial for s in range(1, 80)}
    assert drawn == {"bIII", "half"}
    half = next(p for p in (plan_binary(table=_table(), home_key="Am", piece_bars=50, final_start=49,
                                        medial_span_max=2, seed=s) for s in range(1, 80)) if p.medial == "half")
    assert half.medial_slot == CADENCE_SLOT_PHRASE_ANTECEDENT and half.key_journey == ((1, "Am"),)


def check_a_piece_too_short_for_the_measured_form_is_refused() -> None:
    """MUST REJECT: no first-half fraction leaves room for the medial and a second half -- never clamped."""
    with pytest.raises(AssertionError, match="too short"):
        plan_binary(table=_table(first_half=[0.9, 0.95, 0.97]), home_key="C", piece_bars=20, final_start=19,
                    medial_span_max=2, seed=1)


@pytest.mark.parametrize("mutate, match", [
    (lambda r: r.pop("population"), "population"),
    (lambda r: r.update(first_half=[0.5, 0.4, 0.6]), "ascend"),
    (lambda r: r.update(first_half=[0.4, 0.5, 1.2]), r"outside \[0, 1\]"),
    (lambda r: r.update(population=4), "population 4"),
    (lambda r: r["modes"]["major"]["medials"].update(V={"n": 2, "reopens": 3}), "reopens <= n"),
    (lambda r: r["modes"]["minor"]["medials"].update(half={"n": 1, "reopens": 1}), "cannot be reopened"),
    (lambda r: r["modes"]["major"]["medials"].update(Q={"n": 1, "reopens": 0}), "unknown medial"),
    (lambda r: r["modes"].pop("minor"), "minor"),
    (lambda r: r["modes"]["major"].update(regain=[]), "non-empty"),
])
def check_the_loader_refuses_a_faulty_table(mutate, match) -> None:
    raw = copy.deepcopy(_RAW)
    mutate(raw)
    with pytest.raises(AssertionError, match=match):
        parse_binary_plan(raw=raw, source="fixture")


@pytest.mark.parametrize("name", ["../inventions", "a/b", "a\\b", ".", ".."])
def check_a_slice_name_that_is_a_path_is_refused(name: str) -> None:
    with pytest.raises(AssertionError, match="one slice folder"):
        load_binary_plan(slice_name=name)


def check_the_mined_table_loads() -> None:
    table = load_binary_plan(slice_name="scarlatti_binary")
    assert set(table.modes) == {"major", "minor"} and table.modes["major"].medials["V"].n >= 1
