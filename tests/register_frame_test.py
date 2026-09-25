"""Register frame: the domain types, the artefact loader (happy path + E007 rejects), and the
band-conditioned draw (register_authority_specs.md S4.1, S4.2, S9.1, S12.2 B).

Every reject fixture breaks exactly one rule. The loader rejects run on synthetic artefacts
written to a tmp dir (monkeypatching the mined-dir anchor); the draw runs on the REAL S0 hull
artefact -- the one place a test reads mined numbers, because band-conditioning IS the thing
under test and only the real bimodal prelude marginal exercises it.
"""
import copy
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, InnerRank, RegisterEvent,
                                     RegisterFrame, RegisterScript)
from common.testing.dto_builders import a_scoring
from planner import register_frame_load, register_rank_rows
from planner.register_frame_draw import draw_frame, _feasibility_violations
from planner.register_frame_load import load_register_frame


# ---- domain type invariants -------------------------------------------------

def check_non_exchange_event_may_not_permute_material() -> None:
    with pytest.raises(AssertionError, match="only exchange permutes"):
        RegisterEvent(kind="entry", onset=Fraction(0), carriage={0: ("a", "b")})
    RegisterEvent(kind="exchange", onset=Fraction(0), carriage={0: ("a", "b"), 1: ("b", "a")})


def check_frame_voice_keys_must_agree() -> None:
    with pytest.raises(AssertionError, match="voice keys disagree"):
        RegisterFrame(home={0: HomeBand(70.0, 2)}, shape={0: "flat", 1: "flat"},
                      opening={0: 0}, apex=ApexSpan(1, 4, {0: 80}),
                      gather=__gather(), home_shift=None)


def check_window_needs_an_onset_at_an_event_bar() -> None:
    script = RegisterScript(bars={0: (BarWindow(60, 55, 65), BarWindow(60, 55, 65))},
                            events=(RegisterEvent(kind="entry", onset=Fraction(1),
                                                  carriage={0: ("x", "x")}),))
    bl = Fraction(1)
    assert script.window(voice=0, bar=1, bar_length=bl) is not None       # bar 1 has no event
    with pytest.raises(AssertionError, match="needs an onset"):
        script.window(voice=0, bar=2, bar_length=bl)                      # bar 2 carries the entry
    assert script.window(voice=0, bar=2, bar_length=bl, onset=Fraction(1)) is not None


def check_window_guard_maps_events_to_bars_at_a_non_unit_bar_length() -> None:
    """The event-bar guard uses `event_bar`, not a hard-coded unit bar (#0342): at bar_length 2 an
    event at onset 2 lands in bar 2, and a None-onset read of bar 2 must still refuse. Falsifiable:
    the old `bar_lo <= onset < bar_lo + 1` guard treated bar 2 as [1, 2) and MISSED the onset-2
    event, wrongly allowing the read."""
    bl = Fraction(2)
    script = RegisterScript(bars={0: (BarWindow(60, 55, 65), BarWindow(60, 55, 65))},
                            events=(RegisterEvent(kind="entry", onset=Fraction(2),
                                                  carriage={0: ("x", "x")}),))
    with pytest.raises(AssertionError, match="needs an onset"):
        script.window(voice=0, bar=2, bar_length=bl)                      # event at onset 2 -> bar 2
    assert script.window(voice=0, bar=1, bar_length=bl) is not None       # bar 1 is clean


def check_tacet_is_never_forward_filled() -> None:
    script = RegisterScript(bars={0: (BarWindow(60, 55, 65), None, BarWindow(60, 55, 65))},
                            events=())
    assert script.window(voice=0, bar=2, bar_length=Fraction(1)) is None  # a rest has no register


# ---- loader: happy path -----------------------------------------------------

def check_real_artefacts_load() -> None:
    preludes = load_register_frame(slice_name="preludes")
    assert preludes.population == len(preludes.movements) >= 16
    assert preludes.floor_exception is None
    inventions = load_register_frame(slice_name="inventions")
    assert inventions.floor_exception                            # under-floor, exempted


def check_null_opening_and_gather_impute_to_zero() -> None:
    art = load_register_frame(slice_name="preludes")
    assert any(m.params["top"].gather == 0.0 or m.params["bass"].opening == 0.0 for m in art.movements)


# ---- loader: E007 rejects ---------------------------------------------------

def _dump(tmp_path, monkeypatch, data) -> None:
    slice_dir = tmp_path / "s"
    slice_dir.mkdir()
    (slice_dir / register_frame_load.REGISTER_FRAME_FILE).write_text(yaml.safe_dump(data), encoding="utf-8")
    monkeypatch.setattr(register_frame_load, "_MINED_DIR", tmp_path)


def _valid(**over) -> dict:
    voice = {"home": 70.0, "home_sd": 4.0, "shape": "flat", "apex_h": 12.0, "apex_frac": 0.5,
             "opening": None, "gather": None, "half_delta": 0.0}
    low = dict(voice, home=54.0)
    movement = {"id": 1, "work": "BWV 1", "bars": 30,
                "ranks": {"top": dict(voice), "bass": dict(low)}, "gap_q": {"top_bass": [8.0, 16.0, 24.0]}}
    data = {"corpus_stamp": {"schema": "canonical", "db_label": "canonical.db",
                             "derivations": ["load@2.0.0@t"]},
            "schema": "ranks", "slice": "s", "population": 2, "ranks": ["top", "bass"], "apex_h_log_slope": 1.0,
            "floor_exception": "test",
            "movements": [dict(movement), dict(movement, id=2, work="BWV 2")],
            "seam_bounds": {k: {"p50": 2.0, "p95": 8.0, "p99": 13.0, "n": 100, "trusted": True}
                            for k in ("continuation", "entry", "sequence_walk", "exchange",
                                      "gather")},
            "dispersion": {"home_top": 0.6, "home_bass": 0.6, "apex_h_top": 0.6,
                           "opening_top": 0.6}}
    data.update(over)
    return data


def check_loader_rejects_a_repeated_key(tmp_path, monkeypatch) -> None:
    """S1.0 C22: a repeated key silently overrides the first under plain safe_load; the loader refuses it."""
    _dump(tmp_path, monkeypatch, _valid())
    path = tmp_path / "s" / register_frame_load.REGISTER_FRAME_FILE
    path.write_text(path.read_text(encoding="utf-8") + "population: 3\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="duplicate key 'population'"):
        load_register_frame(slice_name="s")


def check_loader_rejects_an_unknown_top_key(tmp_path, monkeypatch) -> None:
    _dump(tmp_path, monkeypatch, _valid(surprise=1))
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_under_floor_without_exception(tmp_path, monkeypatch) -> None:
    data = _valid()
    del data["floor_exception"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="floor_exception"):
        load_register_frame(slice_name="s")


def check_loader_rejects_missing_dispersion(tmp_path, monkeypatch) -> None:
    data = _valid()
    del data["dispersion"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_a_slice_dominated_by_one_work(tmp_path, monkeypatch) -> None:
    """The quote gate's load-time bound (S6.7): with one work holding every row, the hull blend
    cannot draw from two works. Its only other enforcement was the refused planner_axes parser."""
    data = _valid()
    data["movements"][1]["work"] = data["movements"][0]["work"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="HULL_MAX_WORK_SHARE"):
        load_register_frame(slice_name="s")


def check_loader_rejects_a_missing_movement_key(tmp_path, monkeypatch) -> None:
    data = _valid()
    del data["movements"][0]["gap_q"]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_an_extra_rank_key(tmp_path, monkeypatch) -> None:
    """An inner-rank field on a 2-rank artefact is refused: those fields exist iff len(ranks) >= 3 (RQ14)."""
    data = _valid()
    data["movements"][0]["ranks"]["top"]["reach"] = [-4.0, 6.0]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_rank_names_that_disagree_with_the_rows(tmp_path, monkeypatch) -> None:
    data = _valid()
    data["movements"][0]["ranks"] = {"top": data["movements"][0]["ranks"]["top"],
                                     "low": data["movements"][0]["ranks"]["bass"]}
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="ranks"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("ranks", [["bass", "top"], ["top"], ["top", "mid"], ["top", "top", "bass"]])
def check_loader_rejects_ranks_not_ordered_top_to_bass(tmp_path, monkeypatch, ranks) -> None:
    _dump(tmp_path, monkeypatch, _valid(ranks=ranks))
    with pytest.raises(AssertionError, match="ordered top -> bass|must be distinct"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("mutate", [lambda m: m.pop("id"), lambda m: m.update(movement=["BWV", "1", 1])],
                         ids=["no identity", "two identities"])
def check_loader_rejects_a_row_naming_its_movement_twice_or_not_at_all(tmp_path, monkeypatch, mutate) -> None:
    data = _valid()
    mutate(data["movements"][0])
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="exactly one of"):
        load_register_frame(slice_name="s")


_THREE_RANK_SLICE = "preludes_3v"
_THREE_RANK = (Path(__file__).resolve().parents[1] / "data" / "mined" / _THREE_RANK_SLICE
               / register_frame_load.REGISTER_FRAME_FILE)


def _three_rank() -> dict:
    return yaml.safe_load(_THREE_RANK.read_text(encoding="utf-8"))


def check_the_promoted_three_rank_artefact_loads_with_its_imputations_named() -> None:
    """One `schema: ranks` loader at every N (RQ14): the promoted 3-rank artefact (S2.2) loads by its slice, its
    inner-rank fields required and read, every row a catalogue triple, and each `opening`/`gather` null imputed
    to 0.0 AND named in `imputed` -- the fact its retired S0 reader kept as a None, read here off the raw file."""
    art = load_register_frame(slice_name=_THREE_RANK_SLICE)
    raw = _three_rank()
    assert art.ranks == tuple(raw["ranks"]) and len(art.ranks) == 3 and art.seam_bounds == {}
    assert set(art.rank_seam_bounds) == set(art.ranks) and set(art.floors) == set(register_frame_load.FLOOR_BAR_SETS)
    for row, raw_row in zip(art.movements, raw["movements"], strict=True):
        assert row.movement == tuple(raw_row["movement"]) and row.movement_id is None
        for rank in art.ranks:
            stated = raw_row["ranks"][rank]
            params = row.params[rank]
            assert params.imputed == {k for k in ("opening", "gather") if stated[k] is None}
            assert all(getattr(params, k) == 0.0 for k in params.imputed)


# ---- the rank schema at three ranks: the checks of the retired S0 reader (tools/register_frame_ranks_load.py,
# retired at S2.2), each held against the production loader. Built as parsed YAML: no file, no corpus.

_RANKS3 = ["top", "mid", "bass"]
_STATES3 = ["top", "mid", "bass", "none", "multi"]


def _params3(home: float) -> dict:
    return {"home": home, "home_sd": 3.0, "shape": "mid_crest", "apex_h": 10.0, "apex_frac": 0.4, "opening": None,
            "gather": -3.0, "half_delta": 0.5, "bar_median_home": home, "reach": [-5.0, 6.0]}


def _movement3(number: str) -> dict:
    return {
        "movement": ["BWV", number, 1], "work": f"BWV {number}", "bars": 30, "metre": "4/4",
        "ranks": {"top": _params3(72.0), "mid": _params3(65.0), "bass": _params3(54.0)},
        "gap_q": {"top_mid": [3.0, 8.0, 16.0], "mid_bass": [4.0, 10.0, 20.0], "outer": [12.0, 19.0, 28.0]},
        "state_bars": {s: 3 for s in _STATES3},
        "state_homes": {r: {s: 60.0 for s in _STATES3} for r in _RANKS3},
        "phi": {"mid": {"top": 0.4, "mid": None, "bass": 0.7, "none": 0.6, "multi": None}}}


def _seam3(n: int) -> dict:
    empty = n == 0
    return {"p50": None if empty else 2.0, "p95": None if empty else 7.0, "p99": None if empty else 10.0, "n": n,
            "trusted": n >= 40}


def _floors3(runner_top_mid: float) -> dict:
    return {"companion_companion": {"top": 3.0, "bass": 3.0},
            "companion_runner": {"top": {"mid": runner_top_mid}, "mid": {"top": 2.0, "bass": 1.4},
                                 "bass": {"mid": 2.0}}}


def _frame3(population: int = 2) -> dict:
    sets = register_frame_load.FLOOR_BAR_SETS
    return {
        "corpus_stamp": {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@x"]},
        "schema": "ranks", "slice": "preludes_3v", "population": population, "ranks": list(_RANKS3),
        "apex_h_log_slope": 0.3, "floor_exception": "operator-ruling-2026-09-17-q4",
        "movements": [_movement3(str(861 + i)) for i in range(population)],
        "seam_bounds": {r: {e: _seam3(0 if e == "entry" else 50)
                            for e in ("continuation", "entry", "sequence_walk", "exchange", "gather")} for r in _RANKS3},
        "floors": {sets[0]: _floors3(-1.0), sets[1]: _floors3(0.0)},
        "dispersion": {"home_top": 0.57, "home_mid": 0.56, "home_bass": 0.58, "apex_h_top": 0.57,
                       "opening_top": 0.58}}


def _parse3(raw: dict):
    return register_frame_load.parse_register_frame(raw=raw, source="fixture")


def _rejects3(mutate, fragment: str) -> None:
    raw = _frame3()
    mutate(raw)
    with pytest.raises(AssertionError, match=fragment):
        _parse3(raw)


def check_a_well_formed_three_rank_frame_loads() -> None:
    frame = _parse3(_frame3())
    assert frame.ranks == ("top", "mid", "bass") and frame.population == 2
    assert frame.movements[0].phi["mid"]["mid"] is None and frame.movements[0].params["mid"].reach == (-5.0, 6.0)
    assert frame.floors[register_frame_load.FLOOR_BAR_SETS[0]].companion_runner["mid"] == {"top": 2.0, "bass": 1.4}
    assert frame.rank_seam_bounds["top"]["entry"].n == 0 and frame.rank_seam_bounds["top"]["entry"].p50 is None
    assert frame.movements[0].params["top"].imputed == {"opening"} and frame.movements[0].params["top"].opening == 0.0


def check_both_floor_bar_sets_are_read_back_separately() -> None:
    frame = _parse3(_frame3())
    sets = register_frame_load.FLOOR_BAR_SETS
    assert set(frame.floors) == set(sets)
    assert frame.floors[sets[0]].companion_runner["top"]["mid"] == -1.0
    assert frame.floors[sets[1]].companion_runner["top"]["mid"] == 0.0


def check_gap_and_state_names_follow_the_rank_order() -> None:
    assert register_rank_rows.gap_names(("top", "mid", "bass")) == ("top_mid", "mid_bass", "outer")
    assert register_rank_rows.gap_names(("top", "bass")) == ("top_bass",)
    assert register_rank_rows.state_names(("top", "bass")) == ("top", "bass", "none", "multi")


def _set_floor(bar_set: int, row: str, rank: str, value: object):
    return lambda d: d["floors"][register_frame_load.FLOOR_BAR_SETS[bar_set]][row].__setitem__(rank, value)


@pytest.mark.parametrize("mutate, fragment", [
    (lambda d: d.__setitem__("extra", 1), "keys"),
    (lambda d: d.pop("floors"), "keys"),
    (lambda d: d.__setitem__("schema", "roles"), "schema"),
    (lambda d: d.__setitem__("slice", None), "slice must be named"),
    (lambda d: d.__setitem__("slice", ""), "slice must be named"),
    (lambda d: d.__setitem__("slice", 3), "slice must be named"),
    (lambda d: d.__setitem__("ranks", ["top", "alto", "bass"]), "ranks"),
    (lambda d: d.pop("floor_exception"), "floor_exception"),
    (lambda d: d.__setitem__("population", 3), "population"),
    (lambda d: d["movements"].__setitem__(1, copy.deepcopy(d["movements"][0])), "twice"),
    (lambda d: d["movements"][0].__setitem__("movement", ["BWV", 861, 1]), "triple"),
    (lambda d: d["movements"][0].__setitem__("work", "BWV 999"), "work"),
    (lambda d: d["movements"][0]["ranks"]["mid"].__setitem__("shape", "zigzag"), "shape"),
    (lambda d: d["movements"][0]["ranks"]["top"].__setitem__("reach", [6.0, -5.0]), "ascend"),
    (lambda d: d["movements"][0]["ranks"]["top"].__setitem__("apex_frac", 1.2), "apex_frac"),
    (lambda d: d["movements"][0]["ranks"]["bass"].__setitem__("home", float("nan")), "finite"),
    (lambda d: d["movements"][0]["ranks"]["bass"].__setitem__("home_sd", True), "number"),
    (lambda d: d["movements"][0].__setitem__("metre", "4-4"), "metre"),
    (lambda d: d["movements"][0]["gap_q"].pop("outer"), "gap_q"),
    (lambda d: d["movements"][0]["phi"].__setitem__("top", {s: 0.5 for s in _STATES3}), "phi"),
    (lambda d: d["movements"][0]["state_homes"]["mid"].__setitem__("top+bass", 60.0), "state_homes"),
    (lambda d: d["movements"][0]["state_bars"].__setitem__("none", -1), "count"),
    (lambda d: d["seam_bounds"]["mid"]["entry"].__setitem__("p50", 1.0), "empty kind"),
    (lambda d: d["seam_bounds"]["mid"]["gather"].__setitem__("p99", None), "measured one all three"),
    (_set_floor(0, "companion_runner", "top", {"bass": 2.0}), "companion_runner"),
    (_set_floor(1, "companion_companion", "mid", 3.0), "companion_companion"),
    (lambda d: d.__setitem__("floors", _floors3(-1.0)), "floors"),
    (lambda d: d["floors"].pop(register_frame_load.FLOOR_BAR_SETS[1]), "floors"),
    (lambda d: d["floors"].__setitem__("some_other_bars", _floors3(1.0)), "floors"),
    (lambda d: d.__setitem__("dispersion", {}), "dispersion"),
    (lambda d: d["dispersion"].__setitem__("home_alto", 0.5), "dispersion"),
    (lambda d: d["dispersion"].pop("opening_top"), "dispersion"),
    (lambda d: d["dispersion"].__setitem__("home_mid", "0.56"), "dispersion.home_mid"),
    (lambda d: d["corpus_stamp"].__setitem__("schema", 1), "corpus schema"),
    (lambda d: d["corpus_stamp"].__setitem__("db_label", ""), "db_label"),
    (lambda d: d["corpus_stamp"].__setitem__("derivations", "load@2.0.0@x"), "derivations"),
    (lambda d: d["corpus_stamp"].__setitem__("derivations", ["load@2.0.0@x", 7]), "derivations entries"),
], ids=["unknown top key", "missing floors", "another schema", "null slice", "empty slice", "numeric slice",
        "unknown rank order", "under floor, no ruling",
        "population is not the row count", "duplicated movement", "malformed triple", "work not the movement's",
        "unknown shape", "descending reach", "apex outside the movement", "non-finite home",
        "boolean for a number", "metre not n/d", "missing gap pair", "phi on an outer rank",
        "state outside the vocabulary", "negative bar count", "empty seam kind with quantiles",
        "measured seam kind without quantiles", "runner floor for a non-adjacent companion",
        "companion floor under an inner runner", "floors without their bar set", "missing floor bar set",
        "unknown floor bar set", "empty dispersion", "unknown dispersion key", "missing dispersion key",
        "non-numeric dispersion value", "stamp schema not a schema name", "empty stamp db_label",
        "stamp derivations not a list", "non-string derivation row"])
def check_a_malformed_three_rank_frame_is_refused_naming_the_key(mutate, fragment) -> None:
    _rejects3(mutate, fragment)


def check_a_missing_frame_names_how_to_regenerate_it(tmp_path, monkeypatch) -> None:
    """A 3-rank artefact is MINED (a 2-rank one is restored from git): the refusal names the miner for it."""
    monkeypatch.setattr(register_frame_load, "_MINED_DIR", tmp_path)
    with pytest.raises(AssertionError, match="mine_register_frame_ranks"):
        load_register_frame(slice_name=_THREE_RANK_SLICE)


def _without(path: tuple, raw: dict) -> dict:
    node = raw
    for key in path[:-1]:
        node = node[key]
    del node[path[-1]]
    return raw


@pytest.mark.parametrize("path", [
    ("floors",), ("movements", 0, "phi"), ("movements", 0, "metre"), ("movements", 0, "state_homes"),
    ("movements", 0, "ranks", "mid", "reach"), ("movements", 0, "ranks", "top", "bar_median_home"),
    ("movements", 0, "gap_q", "outer"),
], ids=lambda p: ".".join(str(k) for k in p))
def check_a_three_rank_artefact_missing_an_inner_field_is_refused(path) -> None:
    with pytest.raises(AssertionError, match="keys"):
        register_frame_load.parse_register_frame(raw=_without(path, _three_rank()), source="3-rank")


def check_a_three_rank_artefact_with_corpus_wide_seam_bounds_is_refused() -> None:
    raw = _three_rank()
    raw["seam_bounds"] = raw["seam_bounds"]["top"]
    with pytest.raises(AssertionError, match="keys"):
        register_frame_load.parse_register_frame(raw=raw, source="3-rank, flat bounds")


@pytest.mark.parametrize("stray", [
    lambda d: d.update(floors={}), lambda d: d["movements"][0].update(metre="4/4"),
    lambda d: d["movements"][0].update(phi={}), lambda d: d["movements"][0]["gap_q"].update(outer=[1.0, 2.0, 3.0]),
    lambda d: d["movements"][0]["ranks"]["bass"].update(bar_median_home=54.0),
], ids=["floors", "row metre", "row phi", "outer gap", "rank bar_median_home"])
def check_a_two_rank_artefact_with_an_inner_field_is_refused(tmp_path, monkeypatch, stray) -> None:
    data = _valid()
    stray(data)
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("bound, match", [
    ({"p50": None, "p95": None, "p99": None, "n": 0, "trusted": True}, "false if n=0"),
    ({"p50": 2.0, "p95": None, "p99": 13.0, "n": 10, "trusted": True}, "measured one all three"),
    ({"p50": None, "p95": None, "p99": None, "n": 0, "trusted": False}, "every corpus-wide seam kind is measured"),
], ids=["empty but trusted", "partial quantiles", "empty corpus-wide kind"])
def check_loader_rejects_a_bad_seam_bound(tmp_path, monkeypatch, bound, match) -> None:
    data = _valid()
    data["seam_bounds"]["exchange"] = bound
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match=match):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("mutate, match", [
    (lambda d: d["movements"][0]["ranks"]["top"].update(apex_frac=1.5), "apex_frac"),
    (lambda d: d["movements"][0]["ranks"]["top"].update(home=float("nan")), "finite"),
    (lambda d: d["movements"][0].update(bars=-3), "count"),
    (lambda d: d["movements"][0]["gap_q"].update(top_bass=[16.0, 8.0, 24.0]), "ascend"),
    (lambda d: d["movements"][1].update(id=1), "appears twice"),
    (lambda d: d["movements"][0].update(work=""), "work must name"),
], ids=["apex_frac out of range", "non-finite", "negative count", "descending gap", "duplicate id", "empty work"])
def check_loader_rejects_a_bad_value(tmp_path, monkeypatch, mutate, match) -> None:
    data = _valid()
    mutate(data)
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match=match):
        load_register_frame(slice_name="s")


def check_a_triple_that_disagrees_with_its_work_is_refused() -> None:
    raw = _three_rank()
    raw["movements"][0]["work"] = "BWV 999"
    with pytest.raises(AssertionError, match="does not name movement"):
        register_frame_load.parse_register_frame(raw=raw, source="3-rank, wrong work")


def check_the_frame_refuses_an_inner_rank_that_is_not_framed_or_is_outer() -> None:
    """RegisterFrame.inner (S1.0 C9): an inner rank is a framed, non-outer voice."""
    inner_rank = InnerRank(phi={"top": 0.5}, reach=(-4.0, 6.0), adjacent_gap_q={"top_mid": (3.0, 6.0, 10.0)})
    three = RegisterFrame(home={0: HomeBand(70.0, 2), 1: HomeBand(62.0, 2), 2: HomeBand(50.0, 2)},
                          shape={0: "flat", 1: "flat", 2: "flat"}, opening={0: 0, 1: 0, 2: 0},
                          apex=ApexSpan(bar_lo=1, bar_hi=8, midi_by_voice={0: 80, 1: 72, 2: 60}),
                          gather=GatherSpec(bars_from_end=3, target_by_voice={0: 70, 1: 62, 2: 50}), home_shift=None)
    assert dataclasses.replace(three, inner={1: inner_rank}).inner == {1: inner_rank}
    for bad in ({0: inner_rank}, {2: inner_rank}, {5: inner_rank}):
        with pytest.raises(AssertionError, match="inner ranks"):
            dataclasses.replace(three, inner=bad)


def check_the_contracted_axes_are_home_per_rank_and_the_top_ranks_apex_and_opening() -> None:
    """Only HOME (per rank), the top rank's APEX and OPENING are quantile-drawn; everything else reuses the
    HULL point (operator ruling Q1)."""
    from planner.register_frame_axes import register_axes
    axes = register_axes(artefact=load_register_frame(slice_name="preludes"))
    assert {d.name for d in axes.axes if d.draw == "quantile"} == {
        "home_top", "home_bass", "apex_h_res_top", "opening_top"}
    assert {d.draw for d in axes.axes} == {"quantile", "blend"}


def check_loader_rejects_a_bad_shape_class(tmp_path, monkeypatch) -> None:
    data = _valid()
    data["movements"][0]["ranks"]["top"]["shape"] = "soaring"
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="shape"):
        load_register_frame(slice_name="s")


# ---- the band-conditioned draw ----------------------------------------------

def check_home_stays_in_band_and_excludes_the_lute_mode() -> None:
    scoring = a_scoring()
    homes = [draw_frame(scoring=scoring, slice_name="preludes", total_bars=40, seed=s).home[0].centre
             for s in range(1, 25)]
    lo, hi = scoring.assignments[0].planning_low(), scoring.assignments[0].planning_high()
    assert all(lo <= h <= hi for h in homes)
    assert not any(h < 64 for h in homes), f"a lute-low home leaked through: {[h for h in homes if h < 64]}"


def check_the_draw_preserves_variety() -> None:
    homes = [draw_frame(scoring=a_scoring(), slice_name="preludes", total_bars=40, seed=s).home[0].centre
             for s in range(1, 25)]
    assert max(homes) - min(homes) > 3.0, "the band-nearest mode still spans a real range"


def check_apex_is_detrended_by_length() -> None:
    short = draw_frame(scoring=a_scoring(), slice_name="preludes", total_bars=16, seed=5)
    longer = draw_frame(scoring=a_scoring(), slice_name="preludes", total_bars=180, seed=5)
    # same seed -> same residual quantile; the log-length trend lifts the longer piece's apex
    assert longer.apex.midi_by_voice[0] - longer.home[0].centre > \
        short.apex.midi_by_voice[0] - short.home[0].centre


def check_apex_never_exceeds_the_compass_and_home_shift_is_none() -> None:
    scoring = a_scoring()
    for seed in range(1, 25):
        frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=40, seed=seed)
        assert frame.home_shift is None
        for voice in frame.home:
            assert frame.apex.midi_by_voice[voice] <= scoring.voice_compass()[voice][1]


# ---- rung-0 feasibility rejects (S12.2 B.5; finding #0335 / #0338) ----------

def check_feasibility_flags_an_over_ceiling_apex() -> None:
    """The rung-0 apex check is LIVE, not dead code: an apex above the voice compass ceiling is
    reported. It went unreported while draw_frame silently min()-clamped the apex to the ceiling
    at construction, so the check could never fire (finding #0335)."""
    scoring = a_scoring()
    ceiling = scoring.voice_compass()[0][1]
    frame = RegisterFrame(
        home={0: HomeBand(70.0, 2), 1: HomeBand(54.0, 2)},
        shape={0: "flat", 1: "flat"}, opening={0: 0, 1: 0},
        apex=ApexSpan(1, 40, {0: ceiling + 5, 1: 60}),
        gather=GatherSpec(bars_from_end=3, target_by_voice={0: 68, 1: 47}), home_shift=None)
    violations = _feasibility_violations(frame=frame, scoring=scoring, total_bars=40)
    assert any("apex v0" in v and "over ceiling" in v for v in violations), violations


def check_draw_frame_throws_when_the_apex_is_unattainable(tmp_path, monkeypatch) -> None:
    """Must-reject (E007): an apex the compass cannot hold is redrawn on a sub-seed a bounded
    number of times and then THROWN with the field named -- never silently clamped to the ceiling
    (S12.2 B.5, finding #0335). A synthetic artefact whose upper apex_h is far above any compass
    forces the reject on every sub-seed. Needs >= HULL_BLEND_K (3) movements for the simplex blend."""
    data = _valid()
    data["movements"] = [dict(copy.deepcopy(data["movements"][0]), id=i, work=f"BWV {i}")
                         for i in (1, 2, 3)]     # distinct works: the blend bounds one work's share
    data["population"] = len(data["movements"])
    for movement in data["movements"]:
        movement["ranks"]["top"]["apex_h"] = 200.0       # apex ~ home + ~200 + trend, over any hi
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="apex v0.*over ceiling"):
        draw_frame(scoring=a_scoring(), slice_name="s", total_bars=40, seed=1)


def __gather():
    return GatherSpec(bars_from_end=3, target_by_voice={0: 60})
