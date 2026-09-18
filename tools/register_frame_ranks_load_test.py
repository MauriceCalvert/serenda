"""tools/register_frame_ranks_load: the rank register frame reader.

Falsifiers first (E007): a well-formed 3-rank frame loads, and every malformed level is REJECTED with the
key named. No corpus and no files: the artefact is built as parsed YAML.
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path
from typing import Any, Callable

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import register_frame_ranks_load as rl  # noqa: E402

RANKS = ["top", "mid", "bass"]
STATES = ["top", "mid", "bass", "none", "multi"]


def _params(home: float) -> dict[str, Any]:
    return {"home": home, "home_sd": 3.0, "shape": "mid_crest", "apex_h": 10.0, "apex_frac": 0.4, "opening": None,
            "gather": -3.0, "half_delta": 0.5, "bar_median_home": home, "reach": [-5.0, 6.0]}


def _movement(number: str) -> dict[str, Any]:
    return {
        "movement": ["BWV", number, 1], "work": f"BWV {number}", "bars": 30, "metre": "4/4",
        "ranks": {"top": _params(72.0), "mid": _params(65.0), "bass": _params(54.0)},
        "gap_q": {"top_mid": [3.0, 8.0, 16.0], "mid_bass": [4.0, 10.0, 20.0], "outer": [12.0, 19.0, 28.0]},
        "state_bars": {s: 3 for s in STATES},
        "state_homes": {r: {s: 60.0 for s in STATES} for r in RANKS},
        "phi": {"mid": {"top": 0.4, "mid": None, "bass": 0.7, "none": 0.6, "multi": None}}}


def _seam(n: int) -> dict[str, Any]:
    empty = n == 0
    return {"p50": None if empty else 2.0, "p95": None if empty else 7.0, "p99": None if empty else 10.0, "n": n,
            "trusted": n >= 40}


def _floors(runner_top_mid: float) -> dict[str, Any]:
    return {"companion_companion": {"top": 3.0, "bass": 3.0},
            "companion_runner": {"top": {"mid": runner_top_mid}, "mid": {"top": 2.0, "bass": 1.4},
                                 "bass": {"mid": 2.0}}}


def _frame(population: int = 2) -> dict[str, Any]:
    return {
        "corpus_stamp": {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@x"]},
        "schema": "ranks", "slice": "preludes_3v", "population": population, "ranks": list(RANKS),
        "apex_h_log_slope": 0.3, "floor_exception": "operator-ruling-2026-09-17-q4",
        "movements": [_movement(str(861 + i)) for i in range(population)],
        "seam_bounds": {r: {e: _seam(0 if e == "entry" else 50) for e in rl.SEAM_EVENTS} for r in RANKS},
        "floors": {rl.FLOOR_BAR_SETS[0]: _floors(-1.0), rl.FLOOR_BAR_SETS[1]: _floors(0.0)},
        "dispersion": {"home_top": 0.57, "home_mid": 0.56, "home_bass": 0.58, "apex_h_top": 0.57,
                       "opening_top": 0.58}}


def _rejects(mutate: Callable[[dict[str, Any]], None], fragment: str) -> None:
    raw = _frame()
    mutate(raw)
    with pytest.raises(AssertionError, match=fragment):
        rl.parse_rank_frame(raw, source="fixture")


def check_a_well_formed_frame_loads() -> None:
    frame = rl.parse_rank_frame(_frame(), source="fixture")
    assert frame.ranks == ("top", "mid", "bass") and frame.population == 2
    assert frame.movements[0].phi["mid"]["mid"] is None and frame.movements[0].ranks["mid"].reach == (-5.0, 6.0)
    assert frame.floors[rl.FLOOR_BAR_SETS[0]].companion_runner["mid"] == {"top": 2.0, "bass": 1.4}
    assert frame.seam_bounds["top"]["entry"].n == 0 and frame.seam_bounds["top"]["entry"].p50 is None


def check_both_floor_bar_sets_are_read_back_separately() -> None:
    frame = rl.parse_rank_frame(_frame(), source="fixture")
    assert set(frame.floors) == set(rl.FLOOR_BAR_SETS)
    assert frame.floors[rl.FLOOR_BAR_SETS[0]].companion_runner["top"]["mid"] == -1.0
    assert frame.floors[rl.FLOOR_BAR_SETS[1]].companion_runner["top"]["mid"] == 0.0


def check_dispersion_names_follow_the_ranks() -> None:
    assert rl.dispersion_names(("top", "mid", "bass")) == (
        "home_top", "home_mid", "home_bass", "apex_h_top", "opening_top")
    assert rl.dispersion_names(("top", "bass")) == ("home_top", "home_bass", "apex_h_top", "opening_top")


def check_names_follow_the_rank_order() -> None:
    assert rl.adjacent_gap_names(("top", "mid", "bass")) == ("top_mid", "mid_bass", "outer")
    assert rl.adjacent_gap_names(("top", "bass")) == ("top_bass",)
    assert rl.state_names(("top", "bass")) == ("top", "bass", "none", "multi")


def check_rejects_an_unknown_top_key() -> None:
    _rejects(lambda d: d.__setitem__("extra", 1), "keys")


def check_rejects_a_missing_top_key() -> None:
    _rejects(lambda d: d.pop("floors"), "keys")


def check_rejects_another_schema() -> None:
    _rejects(lambda d: d.__setitem__("schema", "roles"), "schema")


def check_rejects_an_unknown_rank_order() -> None:
    _rejects(lambda d: d.__setitem__("ranks", ["top", "alto", "bass"]), "ranks")


def check_rejects_an_under_floor_population_without_a_ruling() -> None:
    _rejects(lambda d: d.pop("floor_exception"), "floor_exception")


def check_rejects_a_population_that_is_not_the_row_count() -> None:
    _rejects(lambda d: d.__setitem__("population", 3), "population")


def check_rejects_a_duplicated_movement() -> None:
    def twice(d: dict[str, Any]) -> None:
        d["movements"][1] = copy.deepcopy(d["movements"][0])
    _rejects(twice, "twice")


def check_rejects_a_malformed_triple() -> None:
    _rejects(lambda d: d["movements"][0].__setitem__("movement", ["BWV", 861, 1]), "strings")


def check_rejects_a_work_that_is_not_the_movement_s() -> None:
    _rejects(lambda d: d["movements"][0].__setitem__("work", "BWV 999"), "work")


def check_rejects_an_unknown_shape() -> None:
    _rejects(lambda d: d["movements"][0]["ranks"]["mid"].__setitem__("shape", "zigzag"), "shape")


def check_rejects_a_descending_reach() -> None:
    _rejects(lambda d: d["movements"][0]["ranks"]["top"].__setitem__("reach", [6.0, -5.0]), "ascend")


def check_rejects_an_apex_outside_the_movement() -> None:
    _rejects(lambda d: d["movements"][0]["ranks"]["top"].__setitem__("apex_frac", 1.2), "apex_frac")


def check_rejects_a_non_finite_home() -> None:
    _rejects(lambda d: d["movements"][0]["ranks"]["bass"].__setitem__("home", float("nan")), "finite")


def check_rejects_a_boolean_where_a_number_belongs() -> None:
    _rejects(lambda d: d["movements"][0]["ranks"]["bass"].__setitem__("home_sd", True), "number")


def check_rejects_a_missing_gap_pair() -> None:
    _rejects(lambda d: d["movements"][0]["gap_q"].pop("outer"), "gap_q")


def check_rejects_phi_on_an_outer_rank() -> None:
    _rejects(lambda d: d["movements"][0]["phi"].__setitem__("top", {s: 0.5 for s in STATES}), "phi")


def check_rejects_a_state_the_vocabulary_does_not_name() -> None:
    _rejects(lambda d: d["movements"][0]["state_homes"]["mid"].__setitem__("top+bass", 60.0), "state_homes")


def check_rejects_a_negative_bar_count() -> None:
    _rejects(lambda d: d["movements"][0]["state_bars"].__setitem__("none", -1), "count")


def check_rejects_an_empty_seam_type_with_quantiles() -> None:
    _rejects(lambda d: d["seam_bounds"]["mid"]["entry"].__setitem__("p50", 1.0), "empty type")


def check_rejects_a_measured_seam_type_without_quantiles() -> None:
    _rejects(lambda d: d["seam_bounds"]["mid"]["gather"].__setitem__("p99", None), "empty type")


def check_rejects_a_runner_floor_for_a_non_adjacent_companion() -> None:
    _rejects(lambda d: d["floors"][rl.FLOOR_BAR_SETS[0]]["companion_runner"].__setitem__("top", {"bass": 2.0}),
             "companion_runner")


def check_rejects_a_companion_floor_under_an_inner_runner() -> None:
    _rejects(lambda d: d["floors"][rl.FLOOR_BAR_SETS[1]]["companion_companion"].__setitem__("mid", 3.0),
             "companion_companion")


def check_rejects_floors_stamped_without_their_bar_set() -> None:
    _rejects(lambda d: d.__setitem__("floors", _floors(-1.0)), "floors")


def check_rejects_a_missing_floor_bar_set() -> None:
    _rejects(lambda d: d["floors"].pop(rl.FLOOR_BAR_SETS[1]), "floors")


def check_rejects_an_unknown_floor_bar_set() -> None:
    _rejects(lambda d: d["floors"].__setitem__("some_other_bars", _floors(1.0)), "floors")


def check_rejects_an_empty_dispersion() -> None:
    _rejects(lambda d: d.__setitem__("dispersion", {}), "dispersion")


def check_rejects_an_unknown_dispersion_key() -> None:
    _rejects(lambda d: d["dispersion"].__setitem__("home_alto", 0.5), "dispersion")


def check_rejects_a_missing_dispersion_key() -> None:
    _rejects(lambda d: d["dispersion"].pop("opening_top"), "dispersion")


def check_rejects_a_non_numeric_dispersion_value() -> None:
    _rejects(lambda d: d["dispersion"].__setitem__("home_mid", "0.56"), "dispersion.home_mid")


def check_rejects_a_stamp_schema_that_is_not_a_string() -> None:
    _rejects(lambda d: d["corpus_stamp"].__setitem__("schema", 1), "schema must be a non-empty string")


def check_rejects_an_empty_stamp_db_label() -> None:
    _rejects(lambda d: d["corpus_stamp"].__setitem__("db_label", ""), "db_label must be a non-empty string")


def check_rejects_stamp_derivations_that_are_not_a_list() -> None:
    _rejects(lambda d: d["corpus_stamp"].__setitem__("derivations", "load@2.0.0@x"), "derivations must be a list")


def check_rejects_a_non_string_derivation_row() -> None:
    _rejects(lambda d: d["corpus_stamp"].__setitem__("derivations", ["load@2.0.0@x", 7]), "derivations\\[1\\]")


def check_a_missing_file_names_the_regeneration(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="mine_register_frame_ranks"):
        rl.load_rank_frame(tmp_path / "register_frame_ranks.yaml")
