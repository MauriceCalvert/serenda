"""tools/research/register_frame_ranks_load: the staged S2 rank fields of the 3-row register frame (the parts core's K8).

Falsifiers first (E007): every gate the production loader held for these fields until K8 is shown REFUSING the
fault it names, on a hand-built file (no corpus); the reserved row names that left the row schema with the runner
states and the outer gap are refused here; and the JOIN is shown refusing a staged file that is not the promoted
frame's own (another stamp, slice, row order or movement list), on the real files mutated. The real staged file is
read for structure only (no mined value is compared, E008).
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import register_frame_ranks_load as rl  # noqa: E402
from planner.register_frame_load import load_register_frame  # noqa: E402

_SLICE = "preludes_3v"
_ROWS = ["upper", "middle", "lower"]
_STATES = _ROWS + [rl.STATE_NONE, rl.STATE_MULTI]


def _movement(number: str) -> dict:
    return {"movement": ["BWV", number, 1], "metre": "4/4",
            "rows": {r: {"bar_median_home": h, "reach": [-5.0, 6.0]} for r, h in zip(_ROWS, (72.0, 65.0, 54.0))},
            "gap_q": {rl.OUTER_GAP: [12.0, 19.0, 28.0]},
            "state_bars": {s: 3 for s in _STATES},
            "state_homes": {r: {s: 60.0 for s in _STATES} for r in _ROWS},
            "phi": {"middle": {"upper": 0.4, "middle": None, "lower": 0.7, "none": 0.6, "multi": None}}}


def _floors(runner_upper_middle: float) -> dict:
    return {"companion_companion": {"upper": 3.0, "lower": 3.0},
            "companion_runner": {"upper": {"middle": runner_upper_middle}, "middle": {"upper": 2.0, "lower": 1.4},
                                 "lower": {"middle": 2.0}}}


def _ranks() -> dict:
    return {"corpus_stamp": {"schema": "canonical", "db_label": "canonical.db", "derivations": ["load@2.0.0@x"]},
            "schema": rl.SCHEMA_FRAME_RANKS, "slice": _SLICE, "rows": list(_ROWS),
            "movements": [_movement("861"), _movement("862")],
            "floors": {rl.FLOOR_BAR_SETS[0]: _floors(-1.0), rl.FLOOR_BAR_SETS[1]: _floors(0.0)}}


def _real() -> dict:
    return yaml.safe_load(rl.ranks_artefact().read_text(encoding="utf-8"))


def check_the_staged_rank_fields_load_joined_to_the_promoted_frame() -> None:
    """The real staged file loads through its reader, joined to production's promoted frame: one stamp, slice and
    row list, and the frame's movements by catalogue triple in its order (structure only, E008)."""
    frame = load_register_frame(slice_name=_SLICE)
    ranks = rl.load_frame_ranks(frame=frame)
    assert ranks.rows == frame.rows == tuple(_ROWS) and ranks.corpus == frame.corpus
    assert [m.movement for m in ranks.movements] == [m.movement for m in frame.movements]
    assert set(ranks.floors) == set(rl.FLOOR_BAR_SETS)
    assert all(set(m.state_bars) == set(rl.state_names(ranks.rows)) and set(m.phi) == {"middle"}
               for m in ranks.movements)


def check_a_well_formed_file_reads_every_field_under_its_row() -> None:
    ranks = rl.parse_frame_ranks(raw=_ranks(), source="fixture")
    first = ranks.movements[0]
    assert first.movement == ("BWV", "861", 1) and first.metre == "4/4"
    assert first.rows["middle"] == rl.RankRow(bar_median_home=65.0, reach=(-5.0, 6.0))
    assert first.outer_gap_q == (12.0, 19.0, 28.0)
    assert first.phi["middle"]["middle"] is None and first.phi["middle"]["upper"] == 0.4
    assert first.state_homes["lower"]["multi"] == 60.0 and first.state_bars["none"] == 3
    assert ranks.floors[rl.FLOOR_BAR_SETS[0]].companion_runner["upper"]["middle"] == -1.0
    assert ranks.floors[rl.FLOOR_BAR_SETS[1]].companion_runner["upper"]["middle"] == 0.0
    assert ranks.floors[rl.FLOOR_BAR_SETS[0]].companion_runner["middle"] == {"upper": 2.0, "lower": 1.4}


def check_state_names_follow_the_row_order() -> None:
    assert rl.state_names(("upper", "lower")) == ("upper", "lower", "none", "multi")
    assert rl.state_names(("lower", "middle", "upper")) == ("lower", "middle", "upper", "none", "multi")


def _set_floor(bar_set: int, table: str, row: str, value: object):
    return lambda d: d["floors"][rl.FLOOR_BAR_SETS[bar_set]][table].__setitem__(row, value)


def _m(key: str, value: object):
    return lambda d: d["movements"][0].__setitem__(key, value)


@pytest.mark.parametrize("mutate, fragment", [
    (lambda d: d.__setitem__("extra", 1), "keys"),
    (lambda d: d.pop("floors"), "keys"),
    (lambda d: d.__setitem__("population", 2), "keys"),
    (lambda d: d.__setitem__("schema", "rows"), "schema"),
    (lambda d: d.__setitem__("slice", ""), "slice must name"),
    (lambda d: d.__setitem__("rows", ["upper", "lower"]), "must be 3 or more"),
    (lambda d: d.__setitem__("rows", ["upper", "none", "lower"]), "a runner state or the outer gap"),
    (lambda d: d.__setitem__("rows", ["upper", "middle", "multi"]), "a runner state or the outer gap"),
    (lambda d: d.__setitem__("rows", ["outer", "middle", "lower"]), "a runner state or the outer gap"),
    (lambda d: d.__setitem__("rows", ["upper", "middle", "middle"]), "distinct names"),
    (lambda d: d.__setitem__("movements", []), "non-empty list"),
    (_m("movement", ["BWV", 861, 1]), "strings"),
    (_m("work", "BWV 861"), "keys"),
    (_m("metre", "4-4"), "metre"),
    (_m("gap_q", {}), "gap_q"),
    (_m("gap_q", {"outer": [1.0, 2.0, 3.0], "upper_middle": [1.0, 2.0, 3.0]}), "gap_q"),
    (_m("gap_q", {"outer": [3.0, 2.0, 1.0]}), "ascend"),
    (lambda d: d["movements"][0]["rows"]["upper"].__setitem__("reach", [6.0, -5.0]), "ascend"),
    (lambda d: d["movements"][0]["rows"]["upper"].__setitem__("reach", [-5.0, 0.0, 6.0]), "2 numbers"),
    (lambda d: d["movements"][0]["rows"]["lower"].__setitem__("bar_median_home", float("nan")), "finite"),
    (lambda d: d["movements"][0]["rows"]["lower"].__setitem__("bar_median_home", True), "finite number"),
    (lambda d: d["movements"][0]["rows"]["lower"].__setitem__("home", 54.0), "keys"),
    (lambda d: d["movements"][0]["rows"].pop("middle"), "rows"),
    (lambda d: d["movements"][0]["phi"].__setitem__("upper", {s: 0.5 for s in _STATES}), "phi"),
    (lambda d: d["movements"][0].__setitem__("phi", {}), "phi"),
    (lambda d: d["movements"][0]["state_homes"]["middle"].__setitem__("upper+lower", 60.0), "state_homes"),
    (lambda d: d["movements"][0]["state_homes"].pop("lower"), "state_homes"),
    (lambda d: d["movements"][0]["state_bars"].__setitem__("none", -1), "count"),
    (lambda d: d["movements"][0]["state_bars"].pop("multi"), "state_bars"),
    (_set_floor(0, "companion_runner", "upper", {"lower": 2.0}), "companion_runner"),
    (_set_floor(1, "companion_companion", "middle", 3.0), "companion_companion"),
    (_set_floor(0, "companion_companion", "upper", "3.0"), "companion_companion.upper"),
    (lambda d: d.__setitem__("floors", _floors(-1.0)), "floors"),
    (lambda d: d["floors"].pop(rl.FLOOR_BAR_SETS[1]), "floors"),
    (lambda d: d["floors"].__setitem__("some_other_bars", _floors(1.0)), "floors"),
    (lambda d: d["corpus_stamp"].__setitem__("db_label", ""), "db_label"),
], ids=["unknown top key", "missing floors", "a production-only key", "the row schema's name", "empty slice",
        "two rows", "a row named none", "a row named multi", "a row named outer", "a duplicate row",
        "no movements", "malformed triple", "a production-only entry key", "metre not n/d", "no outer gap",
        "an adjacent gap", "descending outer gap", "descending reach", "a reach of three", "non-finite home",
        "boolean for a number", "a production-only row key", "a missing row", "phi on an outer row",
        "no phi for the inner row", "state outside the vocabulary", "a row without state homes",
        "negative bar count", "a state without bars", "runner floor for a non-adjacent companion",
        "companion floor under an inner runner", "a floor that is not a number", "floors without their bar set",
        "missing floor bar set", "unknown floor bar set", "empty stamp db_label"])
def check_a_malformed_file_is_refused_naming_the_key(mutate, fragment) -> None:
    raw = _ranks()
    rl.parse_frame_ranks(raw=copy.deepcopy(raw), source="fixture")
    mutate(raw)
    with pytest.raises(AssertionError, match=fragment):
        rl.parse_frame_ranks(raw=raw, source="fixture")


def _swap(d: dict) -> None:
    d["movements"][0], d["movements"][1] = d["movements"][1], d["movements"][0]


def _rows_bottom_up(d: dict) -> None:
    """The same rows in another order: every key set still parses (a row order is data to the parser), so only the
    join can refuse it."""
    d["rows"] = list(reversed(d["rows"]))


@pytest.mark.parametrize("mutate", [
    lambda d: d["corpus_stamp"].__setitem__("derivations", ["load@2.0.0@2026-01-01T00:00:00"]),
    lambda d: d.__setitem__("slice", "preludes"),
    _rows_bottom_up,
    lambda d: d["movements"].pop(),
    lambda d: d["movements"].append(copy.deepcopy(d["movements"][0]) | {"movement": ["BWV", "999", 1]}),
    _swap,
    lambda d: d["movements"][0].__setitem__("movement", ["BWV", "999", 1]),
], ids=["another corpus stamp", "another slice", "the rows bottom up", "a movement dropped", "a movement added",
        "two movements swapped", "another movement"])
def check_a_staged_file_that_is_not_the_frames_own_is_refused(mutate) -> None:
    """Must-reject: the JOIN. Each fault parses on its own; `require_joined` refuses it against the promoted frame, so
    a census never reads the rank fields of one mine beside the rows of another."""
    frame = load_register_frame(slice_name=_SLICE)
    raw = _real()
    rl.require_joined(ranks=rl.parse_frame_ranks(raw=copy.deepcopy(raw), source="real"), frame=frame, source="real")
    mutate(raw)
    ranks = rl.parse_frame_ranks(raw=raw, source="mutated")
    with pytest.raises(AssertionError, match="one mine"):
        rl.require_joined(ranks=ranks, frame=frame, source="mutated")


def check_a_missing_file_names_how_to_regenerate_it(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(rl, "staged_dir", lambda topic: tmp_path / topic)
    with pytest.raises(AssertionError, match="mine_register_frame_ranks"):
        rl.load_frame_ranks(frame=load_register_frame(slice_name=_SLICE))


def check_a_repeated_key_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The file is read refusing a duplicate key (a repeated key silently overrides the first under safe_load)."""
    text = yaml.safe_dump(_real()) + "slice: preludes_3v\n"
    monkeypatch.setattr(rl, "staged_dir", lambda topic: tmp_path / topic)
    path = rl.ranks_artefact()
    path.parent.mkdir(parents=True)
    path.write_text(text, encoding="utf-8")
    with pytest.raises(AssertionError, match="duplicate key 'slice'"):
        rl.load_frame_ranks(frame=load_register_frame(slice_name=_SLICE))
