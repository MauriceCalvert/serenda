"""The frame's RULE FILES and their loader (`docs/Tier3_Design/violin_prelude.md` S11.0, S11.7), for every genre on the
passage engine (the harness, `tests/solo_line_frame_fixtures.py`).

The committed `frame.yaml` and `passages.yaml` load as the genre's expectation file states them, and every value in
them came through a record held to its provenance (`solo_line_frame_records.checked`). Each refusal ships the input
it must reject (E007): a band key anywhere, a one-witness value without a door, a door without its ruling, a ruling
missing from the header or quoted without its date, a sentence door whose clause is not the ruling's own words, an
unknown door kind, a stray record key -- built on the committed files of each genre declaring the `records` kind,
at the records and rulings its file names -- and, past the records and under every genre, a frame naming two
cadence spans, a section omitting its `timing` or `applied` or naming no timing (L031), a pin order the placement
does not implement, and an other-rank rule the walk's conditioning does not implement.
"""
from __future__ import annotations

import copy
from collections.abc import Mapping
from pathlib import Path

import pytest
import yaml

from composition_model import solo_line_frame_rules
from composition_model.solo_line_frame_records import checked
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_slice import read_grammar
from tests.solo_line_frame_fixtures import GENRES, PassageGenre, declarers, declaring, each_genre

_ROOT = Path(__file__).resolve().parents[1]
_FILES = ("frame.yaml", "passages.yaml")
_BANDS = ("min", "max", "band")


def _doc(genre: PassageGenre, name: str) -> dict:
    return yaml.safe_load((_ROOT / "data" / "grammars" / genre.slice / name).read_text(encoding="utf-8"))


def _records(genre: PassageGenre) -> Mapping[str, object]:
    """The records and rulings of the genre's committed files its `records` must-rejects strip or corrupt."""
    return genre.expected.must_reject["records"]


def _at(doc: dict, path: object) -> dict:
    """The record at `path` (a list of keys and indexes) in a rule file's document."""
    assert isinstance(path, list) and path, f"a record's path is a list of keys, got {path!r}"
    node = doc
    for key in path:
        node = node[key]
    return node


@pytest.mark.parametrize("genre", each_genre())
def check_the_committed_rules_load(genre: PassageGenre) -> None:
    rules, expected = load_frame_rules(slice_name=genre.slice), genre.expected.rules
    assert rules.metres == expected.metres and rules.heads == expected.heads
    assert rules.timings == expected.timings
    assert [s.role for s in rules.sections] == list(expected.order)
    assert [s.role for s in rules.sections if s.timings == ("late",)] == list(expected.late)
    assert all(s.timings in expected.section_timings for s in rules.sections)
    assert [s.role for s in rules.sections if s.applied] == list(expected.applied)
    assert rules.passages.pin_degrees == expected.pin_degrees and rules.passages.walker_step == expected.walker_step


def _each_file() -> list[object]:
    return [pytest.param(genre, name, id=f"{genre.stem}-{name}") for genre in GENRES for name in _FILES]


@pytest.mark.parametrize("genre, name", _each_file())
def check_every_committed_file_passes_the_record_discipline(genre: PassageGenre, name: str) -> None:
    assert checked(doc=_doc(genre, name), path=name)


def _refused(doc: dict, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        checked(doc=doc, path="fixture")


def _each_band() -> list[object]:
    return [pytest.param(genre, band, id=f"{genre.stem}-{band}") for genre in declarers("records") for band in _BANDS]


@pytest.mark.parametrize("genre, band", _each_band())
def check_a_band_key_anywhere_refuses(genre: PassageGenre, band: str) -> None:
    doc = _doc(genre, "frame.yaml")
    _at(doc, _records(genre)["band"])[band] = 3
    _refused(doc, "band key")
    nested = _doc(genre, "frame.yaml")
    nested["sections"]["value"][1][band] = 4                       # inside a record's value, too
    _refused(nested, "band key")


@pytest.mark.parametrize("genre", declaring("records"))
def check_a_one_witness_value_without_a_door_refuses(genre: PassageGenre) -> None:
    doc = _doc(genre, "frame.yaml")
    option = _at(doc, _records(genre)["one_witness"])
    for key in ("door", "ruled", "clause"):
        del option[key]
    _refused(doc, "admitted only through a door")


@pytest.mark.parametrize("genre", declaring("records"))
def check_a_door_without_its_ruling_refuses(genre: PassageGenre) -> None:
    doc = _doc(genre, "frame.yaml")
    del _at(doc, _records(genre)["provisional"])["ruled"]
    _refused(doc, "tagged `ruled")


@pytest.mark.parametrize("genre", declaring("records"))
def check_a_ruling_missing_from_the_header_refuses(genre: PassageGenre) -> None:
    doc = _doc(genre, "frame.yaml")
    del doc["rulings"][_records(genre)["cited"]]
    _refused(doc, "not in the file's rulings header")


@pytest.mark.parametrize("genre", declaring("records"))
def check_a_ruling_without_its_date_or_quote_refuses(genre: PassageGenre) -> None:
    records = _records(genre)
    undated = _doc(genre, "passages.yaml")
    del undated["rulings"][records["undated"]]["date"]
    _refused(undated, f"rulings.{records['undated']} must hold exactly")
    unquoted = _doc(genre, "passages.yaml")
    unquoted["rulings"][records["unquoted"]]["ruling"] = " "
    _refused(unquoted, f"rulings.{records['unquoted']} must hold exactly")
    headless = _doc(genre, "passages.yaml")
    del headless["rulings"]
    _refused(headless, "opens with a `rulings:` header")


@pytest.mark.parametrize("genre", declaring("records"))
def check_a_sentence_door_quotes_its_clause_verbatim(genre: PassageGenre) -> None:
    records = _records(genre)
    missing = _doc(genre, "passages.yaml")
    del _at(missing, records["sentence"])["clause"]
    _refused(missing, "quotes the clause")
    reworded = _doc(genre, "passages.yaml")
    _at(reworded, records["sentence"])["clause"] = records["reworded"]
    _refused(reworded, "not verbatim")
    stray = _doc(genre, "frame.yaml")
    _at(stray, records["provisional"])["clause"] = records["stray_clause"]   # a provisional door quotes no clause
    _refused(stray, "quotes the clause")


@pytest.mark.parametrize("genre", declaring("records"))
def check_an_unknown_door_or_record_key_refuses(genre: PassageGenre) -> None:
    door = _doc(genre, "frame.yaml")
    _at(door, _records(genre)["door"])["door"] = "hunch"
    _refused(door, "must be one of")
    key = _doc(genre, "frame.yaml")
    _at(key, _records(genre)["record"])["weight"] = 2
    _refused(key, "a record holds a `value` and only")


def _loaded_with(monkeypatch: pytest.MonkeyPatch, name: str, doc: dict) -> None:
    """Load the rules with the file `name` replaced by `doc`, the other file as committed."""
    target = name

    def read(*, slice_name: str, name: str) -> dict:
        return copy.deepcopy(doc) if name == target else read_grammar(slice_name=slice_name, name=name)

    load_frame_rules.cache_clear()
    monkeypatch.setattr(solo_line_frame_rules, "read_grammar", read)


@pytest.mark.parametrize("genre", each_genre())
def check_a_frame_names_exactly_one_cadence_span(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "frame.yaml")
    doc["sections"]["value"][-1]["arch"] = "close"
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="exactly one section's `arch` is `close`"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


def _each_stated() -> list[object]:
    return [pytest.param(genre, stated, id=f"{genre.stem}-{stated}") for genre in GENRES
            for stated in ("timing", "applied")]


@pytest.mark.parametrize("genre, stated", _each_stated())
def check_a_section_omitting_its_timing_or_applied_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch,
                                                            stated: str) -> None:
    """L031: a section silent on when it sounds, or on whether it may carry an applied dominant, would decide the
    form by that silence -- the committed file states both on every section, and omission refuses."""
    assert all({"timing", "applied"} <= set(s) for s in _doc(genre, "frame.yaml")["sections"]["value"])
    doc = _doc(genre, "frame.yaml")
    del doc["sections"]["value"][1][stated]
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="omitting either would decide the form by silence"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


@pytest.mark.parametrize("genre", each_genre())
def check_a_section_timing_that_names_no_timing_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "frame.yaml")
    doc["sections"]["value"][1]["timing"] = []
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="lists the timings it sounds in"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


@pytest.mark.parametrize("genre", each_genre())
def check_a_pin_order_the_placement_does_not_implement_refuses(genre: PassageGenre,
                                                               monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "passages.yaml")
    doc["pin"]["order"]["value"] = ["open", "near"]
    _loaded_with(monkeypatch, "passages.yaml", doc)
    with pytest.raises(AssertionError, match="pin.order orders exactly"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


@pytest.mark.parametrize("genre", each_genre())
def check_an_other_rank_rule_the_walk_does_not_implement_refuses(genre: PassageGenre,
                                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "passages.yaml")
    doc["other"]["value"] = "near"
    _loaded_with(monkeypatch, "passages.yaml", doc)
    with pytest.raises(AssertionError, match="other is `far`"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()
