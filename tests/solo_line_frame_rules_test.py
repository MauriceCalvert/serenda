"""The frame's RULE FILES and their loader (`docs/Tier3_Design/violin_prelude.md` S11.0, S11.7).

The committed `frame.yaml` and `passages.yaml` load, and every value in them came through a record held to
its provenance (`solo_line_frame_records.checked`). Each refusal ships the input it must reject (E007): a
band key anywhere, a one-witness value without a door, a door without its ruling, a ruling missing from the
header or quoted without its date, a sentence door whose clause is not the ruling's own words, an unknown
door kind, a stray record key -- and, past the records, a frame naming two cadence spans, a section omitting
its `timing` or `applied` or naming no timing (L031), a pin order the placement does not implement, and an
other-rank rule the walk's conditioning does not implement.
"""
from __future__ import annotations

import copy
from pathlib import Path

import pytest
import yaml

from composition_model import solo_line_frame_rules
from composition_model.solo_line_frame_records import checked
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_slice import read_grammar
from tests.solo_line_frame_fixtures import SLICE

_ROOT = Path(__file__).resolve().parents[1]


def _doc(name: str) -> dict:
    return yaml.safe_load((_ROOT / "data" / "grammars" / SLICE / name).read_text(encoding="utf-8"))


def check_the_committed_rules_load() -> None:
    rules = load_frame_rules(slice_name=SLICE)
    assert rules.metres == ((3, 4),) and rules.heads == (1, 2)
    assert rules.timings == {"major": ("early", "late"), "minor": ("early",)}
    assert [s.role for s in rules.sections] == ["head", "statement", "home", "M1", "M2", "approach", "summit",
                                                "arrival", "return", "final"]
    assert [s.role for s in rules.sections if s.timings == ("late",)] == ["home"]
    assert all(s.timings in (("late",), ("early", "late")) for s in rules.sections)
    assert [s.role for s in rules.sections if s.applied] == ["M1"]
    assert rules.passages.pin_degrees == (1, 5) and rules.passages.walker_step == -1


@pytest.mark.parametrize("name", ["frame.yaml", "passages.yaml"])
def check_every_committed_file_passes_the_record_discipline(name: str) -> None:
    assert checked(doc=_doc(name), path=name)


def _refused(doc: dict, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        checked(doc=doc, path="fixture")


@pytest.mark.parametrize("band", ["min", "max", "band"])
def check_a_band_key_anywhere_refuses(band: str) -> None:
    doc = _doc("frame.yaml")
    doc["lengths"]["statement"][band] = 3
    _refused(doc, "band key")
    nested = _doc("frame.yaml")
    nested["sections"]["value"][1][band] = 4                       # inside a record's value, too
    _refused(nested, "band key")


def check_a_one_witness_value_without_a_door_refuses() -> None:
    doc = _doc("frame.yaml")
    option = doc["pools"]["head"]["options"][0]
    for key in ("door", "ruled", "clause"):
        del option[key]
    _refused(doc, "admitted only through a door")


def check_a_door_without_its_ruling_refuses() -> None:
    doc = _doc("frame.yaml")
    del doc["lengths"]["pin"]["ruled"]
    _refused(doc, "tagged `ruled")


def check_a_ruling_missing_from_the_header_refuses() -> None:
    doc = _doc("frame.yaml")
    del doc["rulings"]["Q15"]
    _refused(doc, "not in the file's rulings header")


def check_a_ruling_without_its_date_or_quote_refuses() -> None:
    undated = _doc("passages.yaml")
    del undated["rulings"]["Q2"]["date"]
    _refused(undated, "rulings.Q2 must hold exactly")
    unquoted = _doc("passages.yaml")
    unquoted["rulings"]["Q15"]["ruling"] = " "
    _refused(unquoted, "rulings.Q15 must hold exactly")
    headless = _doc("passages.yaml")
    del headless["rulings"]
    _refused(headless, "opens with a `rulings:` header")


def check_a_sentence_door_quotes_its_clause_verbatim() -> None:
    missing = _doc("passages.yaml")
    del missing["walker"]["clause"]
    _refused(missing, "quotes the clause")
    reworded = _doc("passages.yaml")
    reworded["walker"]["clause"] = "against a voice leaping by step"
    _refused(reworded, "not verbatim")
    stray = _doc("frame.yaml")
    stray["lengths"]["pin"]["clause"] = "one or two bars"            # a provisional door quotes no clause
    _refused(stray, "quotes the clause")


def check_an_unknown_door_or_record_key_refuses() -> None:
    door = _doc("frame.yaml")
    door["lengths"]["arrival"]["door"] = "hunch"
    _refused(door, "must be one of")
    key = _doc("frame.yaml")
    key["apex"]["weight"] = 2
    _refused(key, "a record holds a `value` and only")


def _loaded_with(monkeypatch: pytest.MonkeyPatch, name: str, doc: dict) -> None:
    """Load the rules with the file `name` replaced by `doc`, the other file as committed."""
    target = name

    def read(*, slice_name: str, name: str) -> dict:
        return copy.deepcopy(doc) if name == target else read_grammar(slice_name=slice_name, name=name)

    load_frame_rules.cache_clear()
    monkeypatch.setattr(solo_line_frame_rules, "read_grammar", read)


def check_a_frame_names_exactly_one_cadence_span(monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc("frame.yaml")
    doc["sections"]["value"][-1]["arch"] = "close"
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="exactly one section's `arch` is `close`"):
        load_frame_rules(slice_name=SLICE)
    load_frame_rules.cache_clear()


@pytest.mark.parametrize("stated", ["timing", "applied"])
def check_a_section_omitting_its_timing_or_applied_refuses(monkeypatch: pytest.MonkeyPatch, stated: str) -> None:
    """L031: a section silent on when it sounds, or on whether it may carry an applied dominant, would decide the
    form by that silence -- the committed file states both on every section, and omission refuses."""
    assert all({"timing", "applied"} <= set(s) for s in _doc("frame.yaml")["sections"]["value"])
    doc = _doc("frame.yaml")
    del doc["sections"]["value"][1][stated]
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="omitting either would decide the form by silence"):
        load_frame_rules(slice_name=SLICE)
    load_frame_rules.cache_clear()


def check_a_section_timing_that_names_no_timing_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc("frame.yaml")
    doc["sections"]["value"][1]["timing"] = []
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="lists the timings it sounds in"):
        load_frame_rules(slice_name=SLICE)
    load_frame_rules.cache_clear()


def check_a_pin_order_the_placement_does_not_implement_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc("passages.yaml")
    doc["pin"]["order"]["value"] = ["open", "near"]
    _loaded_with(monkeypatch, "passages.yaml", doc)
    with pytest.raises(AssertionError, match="pin.order orders exactly"):
        load_frame_rules(slice_name=SLICE)
    load_frame_rules.cache_clear()


def check_an_other_rank_rule_the_walk_does_not_implement_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc("passages.yaml")
    doc["other"]["value"] = "near"
    _loaded_with(monkeypatch, "passages.yaml", doc)
    with pytest.raises(AssertionError, match="other is `far`"):
        load_frame_rules(slice_name=SLICE)
    load_frame_rules.cache_clear()
