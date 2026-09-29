"""Register frame: the domain types, the artefact loader (happy path + E007 rejects), and the
band-conditioned draw (register_authority_specs.md S4.1, S4.2, S9.1, S12.2 B).

Every reject fixture breaks exactly one rule. The loader rejects run on synthetic artefacts
written to a tmp dir (monkeypatching the mined-dir anchor); the draw runs on the REAL S0 hull
artefact -- the one place a test reads mined numbers, because band-conditioning IS the thing
under test and only the real bimodal prelude marginal exercises it.

The artefact is keyed by ROW name since the parts core's K7 (`schema: rows`, nvoice_parts.md S10.6 items 69-72):
its `rows:` list is data, the first row carries the apex span and the quantile-drawn fields, and the draw reads
each PART's declared `artefact_row` home off the scoring's formation -- a scoring with none is refused, so every
draw here scores `a_scoring()` on its shipped formation (`tests.formed_scoring`, instruments untouched).
"""
import copy
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from common.constants_formation import HOME_ARTEFACT_ROW, HOME_BAND_CENTRE
from common.domain import Scoring
from common.domain_formation import HomeSource
from common.domain_register import (ApexSpan, BarWindow, GatherSpec, HomeBand, InnerRank, RegisterEvent,
                                     RegisterFrame, RegisterScript)
from common.testing.dto_builders import a_scoring
from planner import register_frame_load, register_rank_rows, register_rows_inner
from planner.register_frame_draw import draw_frame, _feasibility_violations
from planner.register_frame_load import load_register_frame
from tests.formed_scoring import formed

# The two-hand harpsichord of `a_scoring` on its shipped formation: parts upper/lower read the artefact rows
# upper/lower, one body, so one clearance pair.
_KEYBOARD: Scoring = formed(a_scoring(), formation="keyboard_2")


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
    assert any(m.params["upper"].gather == 0.0 or m.params["lower"].opening == 0.0 for m in art.movements)


def check_the_two_row_artefacts_are_keyed_upper_then_lower() -> None:
    """The K7 re-key: both 2-row artefacts name their rows `[upper, lower]` (the keyboard formation's part homes)
    and the first row, `upper`, carries the apex span."""
    for slice_name in ("preludes", "inventions"):
        art = load_register_frame(slice_name=slice_name)
        assert art.rows == ("upper", "lower") and art.apex_row == "upper", (slice_name, art.rows)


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
                "rows": {"upper": dict(voice), "lower": dict(low)}, "gap_q": {"upper_lower": [8.0, 16.0, 24.0]}}
    data = {"corpus_stamp": {"schema": "canonical", "db_label": "canonical.db",
                             "derivations": ["load@2.0.0@t"]},
            "schema": "rows", "slice": "s", "population": 2, "rows": ["upper", "lower"], "apex_h_log_slope": 1.0,
            "floor_exception": "test",
            "movements": [copy.deepcopy(movement), dict(copy.deepcopy(movement), id=2, work="BWV 2")],
            "seam_bounds": {k: {"p50": 2.0, "p95": 8.0, "p99": 13.0, "n": 100, "trusted": True}
                            for k in ("continuation", "entry", "sequence_walk", "exchange",
                                      "gather")},
            "dispersion": {"home_upper": 0.6, "home_lower": 0.6, "apex_h_upper": 0.6,
                           "opening_upper": 0.6}}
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


def check_loader_rejects_an_extra_row_key(tmp_path, monkeypatch) -> None:
    """An inner-row field on a 2-row artefact is refused: those fields exist iff len(rows) >= 3 (RQ14)."""
    data = _valid()
    data["movements"][0]["rows"]["upper"]["reach"] = [-4.0, 6.0]
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="keys"):
        load_register_frame(slice_name="s")


def check_loader_rejects_row_names_that_disagree_with_the_entries(tmp_path, monkeypatch) -> None:
    data = _valid()
    data["movements"][0]["rows"] = {"upper": data["movements"][0]["rows"]["upper"],
                                    "low": data["movements"][0]["rows"]["lower"]}
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="rows"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("rows, match", [
    (["upper"], "must be 2 or 3 distinct names"),
    (["upper", "middle", "tenor", "lower"], "must be 2 or 3 distinct names"),
    (["upper", "upper"], "must be 2 or 3 distinct names"),
    (["upper", "none"], "must be 2 or 3 distinct names"),
    (["multi", "lower"], "must be 2 or 3 distinct names"),
    (["upper", "outer"], "must be 2 or 3 distinct names"),
    (["Upper", "lower"], "rows must be a list of row names"),
    (["upper", "lower hand"], "rows must be a list of row names"),
    (["upper", ""], "rows must be a list of row names"),
    ("upper, lower", "rows must be a list of row names"),
], ids=["one row", "four rows", "a duplicate row", "a runner state's name", "the other runner state's name",
        "the outer gap's name", "not lowercase", "not a word", "an empty name", "not a list"])
def check_loader_rejects_a_row_list_outside_the_gate(tmp_path, monkeypatch, rows, match) -> None:
    """The row gate (nvoice_parts.md S10.6 item 70): 2 or 3 distinct lowercase names, none a runner state (`none`,
    `multi`) or the gap entry `outer` spells. The ORDER is data -- no ordering is refused (see the next check)."""
    _dump(tmp_path, monkeypatch, _valid(rows=rows))
    with pytest.raises(AssertionError, match=match):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("mutate", [
    lambda d: d.update(ranks=["top", "bass"]),
    lambda d: d.update(ranks=d.pop("rows"), schema="ranks"),
], ids=["a ranks list beside the rows", "the whole pre-K7 rank header"])
def check_loader_rejects_a_leftover_ranks_key(tmp_path, monkeypatch, mutate) -> None:
    """A file still carrying the pre-K7 `ranks:` is refused BY NAME, never read as rows nor reported as a stray
    key: the re-key is top -> upper, bass -> lower, every value unchanged."""
    data = _valid()
    mutate(data)
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="carries `ranks:`, the pre-K7 rank schema"):
        load_register_frame(slice_name="s")


def _lower_first(data: dict) -> dict:
    """*data* (a `_valid` artefact) re-stated with its rows in the order `[lower, upper]`: every entry, gap and the
    apex row's dispersion fields follow the order."""
    data["rows"] = ["lower", "upper"]
    for m in data["movements"]:
        m["gap_q"] = {"lower_upper": m["gap_q"].pop("upper_lower")}
    data["dispersion"] = {"home_lower": 0.6, "home_upper": 0.6, "apex_h_lower": 0.6, "opening_lower": 0.6}
    return data


def check_a_row_order_is_data_and_its_first_row_carries_the_apex(tmp_path, monkeypatch) -> None:
    """`[lower, upper]` loads (the order is data, never a top -> bass rule), and its FIRST row is the apex row: the
    dispersion states apex_h/opening for `lower`, and one stating them for `upper` -- the second row -- is refused.
    Falsifiable: a loader pinning the apex to `upper` (or to rows[-1]) refuses the first file or admits the second."""
    _dump(tmp_path, monkeypatch, _lower_first(_valid()))
    art = load_register_frame(slice_name="s")
    assert art.rows == ("lower", "upper") and art.apex_row == "lower"
    assert set(art.movements[0].gap_q) == {"lower_upper"}
    assert art.movements[0].params["lower"].home == 54.0 and art.movements[0].params["upper"].home == 70.0


def check_the_apex_fields_on_a_row_that_is_not_first_are_refused(tmp_path, monkeypatch) -> None:
    data = _lower_first(_valid())
    data["dispersion"] = {"home_lower": 0.6, "home_upper": 0.6, "apex_h_upper": 0.6, "opening_upper": 0.6}
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="dispersion"):
        load_register_frame(slice_name="s")


@pytest.mark.parametrize("mutate", [lambda m: m.pop("id"), lambda m: m.update(movement=["BWV", "1", 1])],
                         ids=["no identity", "two identities"])
def check_loader_rejects_an_entry_naming_its_movement_twice_or_not_at_all(tmp_path, monkeypatch, mutate) -> None:
    data = _valid()
    mutate(data["movements"][0])
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="exactly one of"):
        load_register_frame(slice_name="s")


_THREE_ROW_SLICE = "preludes_3v"
_THREE_ROW = (Path(__file__).resolve().parents[1] / "data" / "mined" / _THREE_ROW_SLICE
              / register_frame_load.REGISTER_FRAME_FILE)


def _three_row() -> dict:
    return yaml.safe_load(_THREE_ROW.read_text(encoding="utf-8"))


def check_the_promoted_three_row_artefact_loads_with_its_imputations_named() -> None:
    """One `schema: rows` loader at every N (RQ14): the promoted 3-row artefact (S2.2) loads by its slice, its
    inner-row fields required and read, every entry a catalogue triple, and each `opening`/`gather` null imputed
    to 0.0 AND named in `imputed` -- the fact its retired S0 reader kept as a None, read here off the raw file."""
    art = load_register_frame(slice_name=_THREE_ROW_SLICE)
    raw = _three_row()
    assert art.rows == tuple(raw["rows"]) == ("upper", "middle", "lower") and art.seam_bounds == {}
    assert art.apex_row == "upper"
    assert set(art.row_seam_bounds) == set(art.rows) and set(art.floors) == set(register_frame_load.FLOOR_BAR_SETS)
    for entry, raw_entry in zip(art.movements, raw["movements"], strict=True):
        assert entry.movement == tuple(raw_entry["movement"]) and entry.movement_id is None
        for row in art.rows:
            stated = raw_entry["rows"][row]
            params = entry.params[row]
            assert params.imputed == {k for k in ("opening", "gather") if stated[k] is None}
            assert all(getattr(params, k) == 0.0 for k in params.imputed)


# ---- the row schema at three rows: the checks of the retired S0 reader (tools/register_frame_ranks_load.py,
# retired at S2.2), each held against the production loader. Built as parsed YAML: no file, no corpus.

_ROWS3 = ["upper", "middle", "lower"]
_STATES3 = ["upper", "middle", "lower", "none", "multi"]


def _params3(home: float) -> dict:
    return {"home": home, "home_sd": 3.0, "shape": "mid_crest", "apex_h": 10.0, "apex_frac": 0.4, "opening": None,
            "gather": -3.0, "half_delta": 0.5, "bar_median_home": home, "reach": [-5.0, 6.0]}


def _movement3(number: str) -> dict:
    return {
        "movement": ["BWV", number, 1], "work": f"BWV {number}", "bars": 30, "metre": "4/4",
        "rows": {"upper": _params3(72.0), "middle": _params3(65.0), "lower": _params3(54.0)},
        "gap_q": {"upper_middle": [3.0, 8.0, 16.0], "middle_lower": [4.0, 10.0, 20.0], "outer": [12.0, 19.0, 28.0]},
        "state_bars": {s: 3 for s in _STATES3},
        "state_homes": {r: {s: 60.0 for s in _STATES3} for r in _ROWS3},
        "phi": {"middle": {"upper": 0.4, "middle": None, "lower": 0.7, "none": 0.6, "multi": None}}}


def _seam3(n: int) -> dict:
    empty = n == 0
    return {"p50": None if empty else 2.0, "p95": None if empty else 7.0, "p99": None if empty else 10.0, "n": n,
            "trusted": n >= 40}


def _floors3(runner_upper_middle: float) -> dict:
    return {"companion_companion": {"upper": 3.0, "lower": 3.0},
            "companion_runner": {"upper": {"middle": runner_upper_middle}, "middle": {"upper": 2.0, "lower": 1.4},
                                 "lower": {"middle": 2.0}}}


def _frame3(population: int = 2) -> dict:
    sets = register_frame_load.FLOOR_BAR_SETS
    return {
        "corpus_stamp": {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@x"]},
        "schema": "rows", "slice": "preludes_3v", "population": population, "rows": list(_ROWS3),
        "apex_h_log_slope": 0.3, "floor_exception": "operator-ruling-2026-09-17-q4",
        "movements": [_movement3(str(861 + i)) for i in range(population)],
        "seam_bounds": {r: {e: _seam3(0 if e == "entry" else 50)
                            for e in ("continuation", "entry", "sequence_walk", "exchange", "gather")} for r in _ROWS3},
        "floors": {sets[0]: _floors3(-1.0), sets[1]: _floors3(0.0)},
        "dispersion": {"home_upper": 0.57, "home_middle": 0.56, "home_lower": 0.58, "apex_h_upper": 0.57,
                       "opening_upper": 0.58}}


def _parse3(raw: dict):
    return register_frame_load.parse_register_frame(raw=raw, source="fixture")


def _rejects3(mutate, fragment: str) -> None:
    raw = _frame3()
    mutate(raw)
    with pytest.raises(AssertionError, match=fragment):
        _parse3(raw)


def check_a_well_formed_three_row_frame_loads() -> None:
    frame = _parse3(_frame3())
    assert frame.rows == ("upper", "middle", "lower") and frame.population == 2 and frame.apex_row == "upper"
    assert frame.movements[0].phi["middle"]["middle"] is None
    assert frame.movements[0].params["middle"].reach == (-5.0, 6.0)
    assert frame.floors[register_frame_load.FLOOR_BAR_SETS[0]].companion_runner["middle"] == {"upper": 2.0,
                                                                                               "lower": 1.4}
    assert frame.row_seam_bounds["upper"]["entry"].n == 0 and frame.row_seam_bounds["upper"]["entry"].p50 is None
    assert frame.movements[0].params["upper"].imputed == {"opening"}
    assert frame.movements[0].params["upper"].opening == 0.0


def check_both_floor_bar_sets_are_read_back_separately() -> None:
    frame = _parse3(_frame3())
    sets = register_frame_load.FLOOR_BAR_SETS
    assert set(frame.floors) == set(sets)
    assert frame.floors[sets[0]].companion_runner["upper"]["middle"] == -1.0
    assert frame.floors[sets[1]].companion_runner["upper"]["middle"] == 0.0


def check_gap_and_state_names_follow_the_row_order() -> None:
    assert register_rank_rows.gap_names(("upper", "middle", "lower")) == ("upper_middle", "middle_lower", "outer")
    assert register_rank_rows.gap_names(("upper", "lower")) == ("upper_lower",)
    assert register_rank_rows.gap_names(("lower", "upper")) == ("lower_upper",)     # the order is data
    assert register_rows_inner.state_names(("upper", "lower")) == ("upper", "lower", "none", "multi")


def check_the_inner_row_fields_exist_from_three_rows() -> None:
    """`register_rows_inner`: the inner-row fields exist iff the artefact has INNER_ROWS_FROM (3) rows or more."""
    assert register_rows_inner.INNER_ROWS_FROM == 3
    assert not register_rows_inner.inner(("upper", "lower"))
    assert register_rows_inner.inner(("upper", "middle", "lower"))


def _set_floor(bar_set: int, table: str, row: str, value: object):
    return lambda d: d["floors"][register_frame_load.FLOOR_BAR_SETS[bar_set]][table].__setitem__(row, value)


@pytest.mark.parametrize("mutate, fragment", [
    (lambda d: d.__setitem__("extra", 1), "keys"),
    (lambda d: d.pop("floors"), "keys"),
    (lambda d: d.__setitem__("schema", "roles"), "schema"),
    (lambda d: d.__setitem__("slice", None), "slice must be named"),
    (lambda d: d.__setitem__("slice", ""), "slice must be named"),
    (lambda d: d.__setitem__("slice", 3), "slice must be named"),
    (lambda d: d.__setitem__("rows", ["upper", "none", "lower"]), "must be 2 or 3 distinct names"),
    (lambda d: d.__setitem__("rows", ["upper", "alto", "lower"]), "alto"),
    (lambda d: d.pop("floor_exception"), "floor_exception"),
    (lambda d: d.__setitem__("population", 3), "population"),
    (lambda d: d["movements"].__setitem__(1, copy.deepcopy(d["movements"][0])), "twice"),
    (lambda d: d["movements"][0].__setitem__("movement", ["BWV", 861, 1]), "triple"),
    (lambda d: d["movements"][0].__setitem__("work", "BWV 999"), "work"),
    (lambda d: d["movements"][0]["rows"]["middle"].__setitem__("shape", "zigzag"), "shape"),
    (lambda d: d["movements"][0]["rows"]["upper"].__setitem__("reach", [6.0, -5.0]), "ascend"),
    (lambda d: d["movements"][0]["rows"]["upper"].__setitem__("apex_frac", 1.2), "apex_frac"),
    (lambda d: d["movements"][0]["rows"]["lower"].__setitem__("home", float("nan")), "finite"),
    (lambda d: d["movements"][0]["rows"]["lower"].__setitem__("home_sd", True), "number"),
    (lambda d: d["movements"][0].__setitem__("metre", "4-4"), "metre"),
    (lambda d: d["movements"][0]["gap_q"].pop("outer"), "gap_q"),
    (lambda d: d["movements"][0]["phi"].__setitem__("upper", {s: 0.5 for s in _STATES3}), "phi"),
    (lambda d: d["movements"][0]["state_homes"]["middle"].__setitem__("upper+lower", 60.0), "state_homes"),
    (lambda d: d["movements"][0]["state_bars"].__setitem__("none", -1), "count"),
    (lambda d: d["seam_bounds"]["middle"]["entry"].__setitem__("p50", 1.0), "empty kind"),
    (lambda d: d["seam_bounds"]["middle"]["gather"].__setitem__("p99", None), "measured one all three"),
    (_set_floor(0, "companion_runner", "upper", {"lower": 2.0}), "companion_runner"),
    (_set_floor(1, "companion_companion", "middle", 3.0), "companion_companion"),
    (lambda d: d.__setitem__("floors", _floors3(-1.0)), "floors"),
    (lambda d: d["floors"].pop(register_frame_load.FLOOR_BAR_SETS[1]), "floors"),
    (lambda d: d["floors"].__setitem__("some_other_bars", _floors3(1.0)), "floors"),
    (lambda d: d.__setitem__("dispersion", {}), "dispersion"),
    (lambda d: d["dispersion"].__setitem__("home_alto", 0.5), "dispersion"),
    (lambda d: d["dispersion"].pop("opening_upper"), "dispersion"),
    (lambda d: d["dispersion"].__setitem__("home_middle", "0.56"), "dispersion.home_middle"),
    (lambda d: d["corpus_stamp"].__setitem__("schema", 1), "corpus schema"),
    (lambda d: d["corpus_stamp"].__setitem__("db_label", ""), "db_label"),
    (lambda d: d["corpus_stamp"].__setitem__("derivations", "load@2.0.0@x"), "derivations"),
    (lambda d: d["corpus_stamp"].__setitem__("derivations", ["load@2.0.0@x", 7]), "derivations entries"),
], ids=["unknown top key", "missing floors", "another schema", "null slice", "empty slice", "numeric slice",
        "a reserved row name", "a row no entry carries", "under floor, no ruling",
        "population is not the entry count", "duplicated movement", "malformed triple", "work not the movement's",
        "unknown shape", "descending reach", "apex outside the movement", "non-finite home",
        "boolean for a number", "metre not n/d", "missing gap pair", "phi on an outer row",
        "state outside the vocabulary", "negative bar count", "empty seam kind with quantiles",
        "measured seam kind without quantiles", "runner floor for a non-adjacent companion",
        "companion floor under an inner runner", "floors without their bar set", "missing floor bar set",
        "unknown floor bar set", "empty dispersion", "unknown dispersion key", "missing dispersion key",
        "non-numeric dispersion value", "stamp schema not a schema name", "empty stamp db_label",
        "stamp derivations not a list", "non-string derivation row"])
def check_a_malformed_three_row_frame_is_refused_naming_the_key(mutate, fragment) -> None:
    _rejects3(mutate, fragment)


def check_a_missing_frame_names_how_to_regenerate_it(tmp_path, monkeypatch) -> None:
    """A 3-row artefact is MINED (a 2-row one is restored from git): the refusal names the miner for it."""
    monkeypatch.setattr(register_frame_load, "_MINED_DIR", tmp_path)
    with pytest.raises(AssertionError, match="mine_register_frame_ranks"):
        load_register_frame(slice_name=_THREE_ROW_SLICE)


def _without(path: tuple, raw: dict) -> dict:
    node = raw
    for key in path[:-1]:
        node = node[key]
    del node[path[-1]]
    return raw


@pytest.mark.parametrize("path", [
    ("floors",), ("movements", 0, "phi"), ("movements", 0, "metre"), ("movements", 0, "state_homes"),
    ("movements", 0, "rows", "middle", "reach"), ("movements", 0, "rows", "upper", "bar_median_home"),
    ("movements", 0, "gap_q", "outer"),
], ids=lambda p: ".".join(str(k) for k in p))
def check_a_three_row_artefact_missing_an_inner_field_is_refused(path) -> None:
    with pytest.raises(AssertionError, match="keys"):
        register_frame_load.parse_register_frame(raw=_without(path, _three_row()), source="3-row")


def check_a_three_row_artefact_with_corpus_wide_seam_bounds_is_refused() -> None:
    raw = _three_row()
    raw["seam_bounds"] = raw["seam_bounds"]["upper"]
    with pytest.raises(AssertionError, match="keys"):
        register_frame_load.parse_register_frame(raw=raw, source="3-row, flat bounds")


@pytest.mark.parametrize("stray", [
    lambda d: d.update(floors={}), lambda d: d["movements"][0].update(metre="4/4"),
    lambda d: d["movements"][0].update(phi={}), lambda d: d["movements"][0]["gap_q"].update(outer=[1.0, 2.0, 3.0]),
    lambda d: d["movements"][0]["rows"]["lower"].update(bar_median_home=54.0),
], ids=["floors", "entry metre", "entry phi", "outer gap", "row bar_median_home"])
def check_a_two_row_artefact_with_an_inner_field_is_refused(tmp_path, monkeypatch, stray) -> None:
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
    (lambda d: d["movements"][0]["rows"]["upper"].update(apex_frac=1.5), "apex_frac"),
    (lambda d: d["movements"][0]["rows"]["upper"].update(home=float("nan")), "finite"),
    (lambda d: d["movements"][0].update(bars=-3), "count"),
    (lambda d: d["movements"][0]["gap_q"].update(upper_lower=[16.0, 8.0, 24.0]), "ascend"),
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
    raw = _three_row()
    raw["movements"][0]["work"] = "BWV 999"
    with pytest.raises(AssertionError, match="does not name movement"):
        register_frame_load.parse_register_frame(raw=raw, source="3-row, wrong work")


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


def check_the_contracted_axes_are_home_per_row_and_the_first_rows_apex_and_opening() -> None:
    """Only HOME (per row), the first row's APEX and OPENING are quantile-drawn; everything else reuses the
    HULL point (operator ruling Q1). The columns keep the S1 order: field-major, the rows in the artefact's order."""
    from planner.register_frame_axes import register_axes
    axes = register_axes(artefact=load_register_frame(slice_name="preludes"))
    assert {d.name for d in axes.axes if d.draw == "quantile"} == {
        "home_upper", "home_lower", "apex_h_res_upper", "opening_upper"}
    assert {d.draw for d in axes.axes} == {"quantile", "blend"}
    assert [d.name for d in axes.axes] == [f"{f}_{r}" for f in ("home", "home_sd", "apex_h_res", "apex_frac",
                                                                 "opening", "gather") for r in ("upper", "lower")]


def check_the_quantile_axes_follow_the_first_row_whatever_its_name(tmp_path, monkeypatch) -> None:
    """The first-row draws belong to the artefact's FIRST row, named by data: `[lower, upper]` quantile-draws
    `apex_h_res_lower` and `opening_lower`, and blends the upper row's."""
    from planner.register_frame_axes import register_axes
    _dump(tmp_path, monkeypatch, _lower_first(_valid()))
    axes = register_axes(artefact=load_register_frame(slice_name="s"))
    assert {d.name for d in axes.axes if d.draw == "quantile"} == {
        "home_lower", "home_upper", "apex_h_res_lower", "opening_lower"}


def check_loader_rejects_a_bad_shape_class(tmp_path, monkeypatch) -> None:
    data = _valid()
    data["movements"][0]["rows"]["upper"]["shape"] = "soaring"
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="shape"):
        load_register_frame(slice_name="s")


# ---- the band-conditioned draw ----------------------------------------------

def check_home_stays_in_band_and_excludes_the_lute_mode() -> None:
    scoring = _KEYBOARD
    homes = [draw_frame(scoring=scoring, slice_name="preludes", total_bars=40, seed=s).home[0].centre
             for s in range(1, 25)]
    lo, hi = scoring.assignments[0].planning_low(), scoring.assignments[0].planning_high()
    assert all(lo <= h <= hi for h in homes)
    assert not any(h < 64 for h in homes), f"a lute-low home leaked through: {[h for h in homes if h < 64]}"


def check_the_draw_preserves_variety() -> None:
    homes = [draw_frame(scoring=_KEYBOARD, slice_name="preludes", total_bars=40, seed=s).home[0].centre
             for s in range(1, 25)]
    assert max(homes) - min(homes) > 3.0, "the band-nearest mode still spans a real range"


def check_apex_is_detrended_by_length() -> None:
    short = draw_frame(scoring=_KEYBOARD, slice_name="preludes", total_bars=16, seed=5)
    longer = draw_frame(scoring=_KEYBOARD, slice_name="preludes", total_bars=180, seed=5)
    # same seed -> same residual quantile; the log-length trend lifts the longer piece's apex
    assert longer.apex.midi_by_voice[0] - longer.home[0].centre > \
        short.apex.midi_by_voice[0] - short.home[0].centre


def check_apex_never_exceeds_the_compass_and_home_shift_is_none() -> None:
    scoring = _KEYBOARD
    for seed in range(1, 25):
        frame = draw_frame(scoring=scoring, slice_name="preludes", total_bars=40, seed=seed)
        assert frame.home_shift is None
        for voice in frame.home:
            assert frame.apex.midi_by_voice[voice] <= scoring.voice_compass()[voice][1]


# ---- the draw by PART (the parts core's K7, nvoice_parts.md S3.1, S10.6 items 68-72) ----------------------------
# A synthetic artefact whose two rows are told apart by every drawn field: the homes are CONSTANT per row (so the
# quantile-drawn centre is exact), the blended fields vary by +-0.1 across three distinct works (so the hull blend's
# bound check has a range to sit in) and round to one value; the upper row is a late singleton (a tight apex window
# at its apex_frac) and the lower row a corridor (the whole piece).

_BY_ROW: dict[str, dict] = {
    "upper": {"home": 70.0, "shape": "late_singleton", "apex_h": 12.0, "apex_frac": 0.5, "opening": 3.0,
              "gather": -2.0},
    "lower": {"home": 54.0, "shape": "flat", "apex_h": 5.0, "apex_frac": 0.9, "opening": -1.0, "gather": -4.0},
}
_DRAW_BARS: int = 40
_SINGLETON_SPAN: tuple[int, int] = (19, 21)       # round(0.5 x 40) = 20, +-1
_CORRIDOR_SPAN: tuple[int, int] = (1, _DRAW_BARS)


def _by_row_artefact(tmp_path, monkeypatch, *, lower_first: bool = False) -> None:
    data = _valid()
    data["movements"] = []
    for i, d in enumerate((-0.1, 0.0, 0.1), start=1):
        rows = {row: {"home": v["home"], "home_sd": 4.0 + d, "shape": v["shape"], "apex_h": v["apex_h"] + d,
                      "apex_frac": v["apex_frac"] + d / 10, "opening": v["opening"] + d, "gather": v["gather"] + d,
                      "half_delta": 0.0} for row, v in _BY_ROW.items()}
        data["movements"].append({"id": i, "work": f"BWV {i}", "bars": 30, "rows": rows,
                                  "gap_q": {"upper_lower": [8.0, 16.0, 24.0]}})
    data["population"] = len(data["movements"])
    _dump(tmp_path, monkeypatch, _lower_first(data) if lower_first else data)


def _lower_part_first() -> Scoring:
    """keyboard_2 with its parts in the order [lower, upper], each on its own hand: part 0 declares `row: lower`
    and rides the LEFT hand, part 1 declares `row: upper` on the right. Built past the loader, which refuses a
    foundation that is not the last part; the body order still names upper above lower, so the one clearance pair
    is (1, 0)."""
    keyboard = _KEYBOARD.formation
    assert keyboard is not None
    swapped = dataclasses.replace(keyboard, parts=(keyboard.parts[1], keyboard.parts[0]))
    assert [p.home.row for p in swapped.parts] == ["lower", "upper"]
    hands = a_scoring().assignments
    return dataclasses.replace(a_scoring(assignments={0: hands[1], 1: hands[0]}, preferences={0: "low", 1: "high"}),
                               formation=swapped)


def _summary(frame: RegisterFrame) -> dict:
    return {"home": {p: b.centre for p, b in frame.home.items()}, "shape": dict(frame.shape),
            "opening": dict(frame.opening), "gather": dict(frame.gather.target_by_voice),
            "apex_span": (frame.apex.bar_lo, frame.apex.bar_hi)}


def check_the_draw_reads_each_parts_declared_row(tmp_path, monkeypatch) -> None:
    """Every drawn field of a part comes from the row its home DECLARES, never from its index: keyboard_2 draws
    part 0 from `upper`; with the parts reordered (part 0 declaring `lower`) part 0 draws the lower row's home,
    shape, opening and gather. Falsifiable: a "row i on part i" draw gives the reordered part 0 the upper row's home
    (70, outside its left-hand band -- the quantile draw returns the unclamped median) and the upper shape."""
    _by_row_artefact(tmp_path, monkeypatch)
    upper_first = {"home": {0: 70.0, 1: 54.0}, "shape": {0: "late_singleton", 1: "flat"}, "opening": {0: 3, 1: -1},
                   "gather": {0: 68, 1: 50}, "apex_span": _SINGLETON_SPAN}
    assert _summary(draw_frame(scoring=_KEYBOARD, slice_name="s", total_bars=_DRAW_BARS, seed=1)) == upper_first
    swapped = _summary(draw_frame(scoring=_lower_part_first(), slice_name="s", total_bars=_DRAW_BARS, seed=1))
    assert swapped == {"home": {0: 54.0, 1: 70.0}, "shape": {0: "flat", 1: "late_singleton"},
                       "opening": {0: -1, 1: 3}, "gather": {0: 50, 1: 68}, "apex_span": _SINGLETON_SPAN}


def check_the_apex_span_belongs_to_the_part_holding_the_first_row(tmp_path, monkeypatch) -> None:
    """The apex span is drawn from the shape and apex_frac of the ARTEFACT's first row, on whichever part declares
    it: `[upper, lower]` gives the upper row's late-singleton window (the upper part is part 0 on keyboard_2, part 1
    reordered), and `[lower, upper]` on the same formation gives the lower row's corridor. Falsifiable: an apex read
    off part 0 (the retired `layout.top`) gives the corridor on the reordered formation and the singleton here."""
    _by_row_artefact(tmp_path, monkeypatch, lower_first=True)
    lower_apex = draw_frame(scoring=_KEYBOARD, slice_name="s", total_bars=_DRAW_BARS, seed=1)
    assert (lower_apex.apex.bar_lo, lower_apex.apex.bar_hi) == _CORRIDOR_SPAN
    assert lower_apex.shape == {0: "late_singleton", 1: "flat"}      # the parts still read their own rows
    assert {p: b.centre for p, b in lower_apex.home.items()} == {0: 70.0, 1: 54.0}


def _scoring_with_homes(*homes: HomeSource) -> Scoring:
    """keyboard_2's parts with their homes replaced (built past the loader)."""
    keyboard = _KEYBOARD.formation
    assert keyboard is not None and len(homes) == len(keyboard.parts)
    parts = tuple(dataclasses.replace(p, home=h) for p, h in zip(keyboard.parts, homes))
    return dataclasses.replace(_KEYBOARD, formation=dataclasses.replace(keyboard, parts=parts))


@pytest.mark.parametrize("scoring, match", [
    (a_scoring(), "carries no formation"),
    (_scoring_with_homes(HomeSource(kind=HOME_BAND_CENTRE, half_width=5),
                         HomeSource(kind=HOME_ARTEFACT_ROW, row="lower")), "homes are drawn from T1"),
    (_scoring_with_homes(HomeSource(kind=HOME_ARTEFACT_ROW, row="middle"),
                         HomeSource(kind=HOME_ARTEFACT_ROW, row="lower")), "which the artefact does not carry"),
    (_scoring_with_homes(HomeSource(kind=HOME_ARTEFACT_ROW, row="upper"),
                         HomeSource(kind=HOME_ARTEFACT_ROW, row="upper")), "one row per seated part"),
], ids=["no formation", "a band_centre home", "a row the artefact lacks", "two parts on one row"])
def check_the_draw_refuses_by_name(scoring: Scoring, match: str) -> None:
    """Must-rejects (E007): the draw is by part, so a scoring with no formation, a part whose home is not an
    artefact row, a row the artefact lacks, and parts not claiming the rows one to one are each refused by name."""
    with pytest.raises(AssertionError, match=match):
        draw_frame(scoring=scoring, slice_name="preludes", total_bars=_DRAW_BARS, seed=1)


def check_the_draw_refuses_a_three_row_artefact(tmp_path, monkeypatch) -> None:
    """Must-reject: a 3-row artefact's middle row is KB3's; the draw refuses it by name even when the artefact keys
    the hull blend (by id) and the formation's three parts claim its three rows one to one."""
    raw = _frame3(population=3)
    for i, entry in enumerate(raw["movements"], start=1):
        del entry["movement"]
        entry["id"] = i
        for params in entry["rows"].values():     # the blended fields vary, so the hull blend has a range
            params.update(home_sd=3.0 + i / 10, apex_h=10.0 + i / 10, apex_frac=0.4 + i / 100,
                          gather=-3.0 + i / 10)
    slice_dir = tmp_path / "s3"
    slice_dir.mkdir()
    (slice_dir / register_frame_load.REGISTER_FRAME_FILE).write_text(yaml.safe_dump(raw), encoding="utf-8")
    monkeypatch.setattr(register_frame_load, "_MINED_DIR", tmp_path)
    hands = a_scoring().assignments
    three = formed(a_scoring(assignments={0: hands[0], 1: hands[0], 2: hands[1]},
                             preferences={0: "high", 1: "mid", 2: "low"}), formation="keyboard_3_rh")
    with pytest.raises(AssertionError, match="a 3-row artefact's middle row"):
        draw_frame(scoring=three, slice_name="s3", total_bars=_DRAW_BARS, seed=1)


def check_a_duo_and_a_keyboard_draw_the_same_homes_on_the_same_bands() -> None:
    """duo_2 and keyboard_2 declare the same rows (upper, lower), so on the same instruments one seed draws the
    same frame: the body topology never enters the draw (it enters the feasibility, next check)."""
    from planner.register_frame_axes import register_axes
    from planner.register_frame_draw import _draw
    artefact = load_register_frame(slice_name="preludes")
    axes = register_axes(artefact=artefact)
    duo = formed(a_scoring(), formation="duo_2")
    for seed in range(1, 7):
        assert (_draw(artefact=artefact, axes=axes, scoring=duo, total_bars=_DRAW_BARS, seed=seed)
                == _draw(artefact=artefact, axes=axes, scoring=_KEYBOARD, total_bars=_DRAW_BARS, seed=seed)), seed


def _close_homes(upper: float, lower: float) -> RegisterFrame:
    return RegisterFrame(home={0: HomeBand(upper, 2), 1: HomeBand(lower, 2)}, shape={0: "flat", 1: "flat"},
                         opening={0: 0, 1: 0}, apex=ApexSpan(1, _DRAW_BARS, {0: 80, 1: 60}),
                         gather=GatherSpec(bars_from_end=3, target_by_voice={0: 68, 1: 47}), home_shift=None)


def check_the_home_clearance_binds_one_bodys_adjacent_parts_only() -> None:
    """S10.6 item 72: the clearance binds each `order_pairs()` pair -- adjacent parts of one body, upper first --
    never two players. Homes 4 apart are refused on keyboard_2's one pair and admitted on duo_2 (two bodies); on the
    reordered keyboard the pair is (1, 0), so part 0 sitting above part 1 is refused under that name."""
    close = _close_homes(62.0, 58.0)
    assert any("home clearance v0-v1" in v for v in _feasibility_violations(
        frame=close, scoring=_KEYBOARD, total_bars=_DRAW_BARS))
    assert not any("clearance" in v for v in _feasibility_violations(
        frame=close, scoring=formed(a_scoring(), formation="duo_2"), total_bars=_DRAW_BARS))
    assert any("home clearance v1-v0" in v for v in _feasibility_violations(
        frame=_close_homes(58.0, 54.0), scoring=_lower_part_first(), total_bars=_DRAW_BARS))


# ---- rung-0 feasibility rejects (S12.2 B.5; finding #0335 / #0338) ----------

def check_feasibility_flags_an_over_ceiling_apex() -> None:
    """The rung-0 apex check is LIVE, not dead code: an apex above the voice compass ceiling is
    reported. It went unreported while draw_frame silently min()-clamped the apex to the ceiling
    at construction, so the check could never fire (finding #0335)."""
    scoring = _KEYBOARD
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
        movement["rows"]["upper"]["apex_h"] = 200.0       # apex ~ home + ~200 + trend, over any hi
    _dump(tmp_path, monkeypatch, data)
    with pytest.raises(AssertionError, match="apex v0.*over ceiling"):
        draw_frame(scoring=_KEYBOARD, slice_name="s", total_bars=40, seed=1)


def __gather():
    return GatherSpec(bars_from_end=3, target_by_voice={0: 60})
