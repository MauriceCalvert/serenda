"""The frame's RULE FILES and their loader (`docs/Tier3_Design/violin_prelude.md` S11.0, S11.7;
`cello_prelude_passage.md` S5.4, S7.0), for every genre on the passage engine (the harness,
`tests/solo_line_frame_fixtures.py`).

The committed `frame.yaml` and `passages.yaml` load as the genre's expectation file states them -- the mandatory
records' values by name among them -- and every value in
them came through a record held to its provenance (`solo_line_frame_records.checked`). Each refusal ships the input
it must reject (E007): a band key anywhere, a one-witness value without a door, a two-witness value whose witnesses
are ONE piece without a door (B2), a witness not naming its movement, a door without its ruling, a ruling missing
from the header or quoted without its date, a sentence door whose clause is not the ruling's own words, an unknown
door kind, a stray record key -- built on the committed files of each genre declaring the `records` kind, at the
records and rulings its file names -- and, past the records and under every genre, a frame naming two cadence spans,
a section omitting its `timing`, `applied` or `anchor` or naming no timing (L031), a head pool naming a metre the
metre pool does not draw or silent on one it does (G3), a pin order the placement does not implement, and each
MANDATORY record -- `dominant` (G4), `other` (G7), `spacing` (G5), `departure_bass` and its `near` and `member` (G8)
-- absent, or naming a value the engine does not implement. `anchor: none` loads as a section with no anchor.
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
_NONE = "none"                    # a section's stated `anchor` when its first bar keeps to no degree
_OMITTED = object()               # a section with no `anchor` key at all
_UNDRAWN = "5/4"                  # a metre label no pool draws
# The records every slice must state (P5), each by the file and top-level key that holds it.
_MANDATORY = (("frame.yaml", ("dominant",)), ("passages.yaml", ("other",)), ("passages.yaml", ("spacing",)),
              ("passages.yaml", ("departure_bass",)))
# A value of each mandatory record the engine does not implement: the file, the record (and key in its value), the
# value, and what the refusal names.
_UNKNOWN = (("frame.yaml", ("dominant",), "highest", "dominant is one of"),
            ("passages.yaml", ("spacing",), 0, "spacing is whole semitones, at least 1"),
            ("passages.yaml", ("spacing",), "wide", "spacing is whole semitones, at least 1"),
            ("passages.yaml", ("departure_bass", "near"), "high", "departure_bass.near is whole semitones"),
            ("passages.yaml", ("departure_bass", "member"), "root", "departure_bass.member one of"))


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


@pytest.mark.parametrize("genre", each_genre())
def check_the_mandatory_records_load_as_the_expectation_file_states(genre: PassageGenre) -> None:
    """The VALUE each slice states for its mandatory records (P5) -- the dominant coordinate (G4), the other rank
    (G7), the fall's spacing (G5) and the departure's bass (G8) -- as loaded: a wrong value is caught here, by name,
    not only through the census numbers it would move (Chaz, commit 5's review)."""
    rules, expected = load_frame_rules(slice_name=genre.slice), genre.expected.rules
    passages = rules.passages
    assert (rules.dominant, passages.other, passages.spacing) == (expected.dominant, expected.other, expected.spacing)
    assert {"near": passages.departure_near, "member": passages.departure_member} == dict(expected.departure_bass)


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
def check_two_witnesses_of_one_piece_without_a_door_refuse(genre: PassageGenre) -> None:
    """B2 (`cello_prelude_passage.md` S7.0): witnesses count by PIECE, so two passages of one movement are one
    witness -- the genre's own such record, its door removed, refuses."""
    doc = _doc(genre, "frame.yaml")
    record = _at(doc, _records(genre)["one_piece"])
    assert len(record["witnesses"]) >= 2, "the fixture's record names two passages"
    for key in ("door", "ruled"):
        del record[key]
    _refused(doc, "two passages of one piece are one witness")


@pytest.mark.parametrize("genre", declaring("records"))
def check_a_witness_not_naming_its_movement_refuses(genre: PassageGenre) -> None:
    doc = _doc(genre, "frame.yaml")
    record = _at(doc, _records(genre)["one_piece"])
    record["witnesses"][0] = record["witnesses"][0].split(" ", 2)[-1]     # its bars alone, the movement dropped
    _refused(doc, "each naming its movement first")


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


@pytest.mark.parametrize("genre", each_genre())
def check_a_drawn_head_length_with_no_figure_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    """G3's rewrite of V1's head assert (cello_prelude_passage.md S5.4): every head length a metre draws has a figure
    in passages.yaml, per metre. Must reject: the first drawn metre gains a length one longer than its longest, with a
    door of the file's own ruling and no figure."""
    doc = _doc(genre, "frame.yaml")
    pool = doc["pools"]["head"]
    label = next(key for key in pool if key != "note")
    options = pool[label]
    options.append({"value": max(option["value"] for option in options) + 1, "door": "provisional",
                    "ruled": next(iter(doc["rulings"]))})
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="a head figure for every drawn head length of every metre"):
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
    with pytest.raises(AssertionError, match="would decide the form by silence"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


@pytest.mark.parametrize("genre", each_genre())
def check_a_section_omitting_its_anchor_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    """D4, L031: an anchor is a guard, and "nobody said" must not mean "off" -- every committed section states
    `anchor`, and a section omitting it, or stating no name, refuses."""
    assert all("anchor" in s for s in _doc(genre, "frame.yaml")["sections"]["value"])
    for anchor in (_OMITTED, None):
        doc = _doc(genre, "frame.yaml")
        section = doc["sections"]["value"][1]
        del section["anchor"]
        section.update({} if anchor is _OMITTED else {"anchor": anchor})
        _loaded_with(monkeypatch, "frame.yaml", doc)
        with pytest.raises(AssertionError, match="would decide the form by silence"):
            load_frame_rules(slice_name=genre.slice)
        load_frame_rules.cache_clear()


@pytest.mark.parametrize("genre", each_genre())
def check_anchor_none_is_a_section_with_no_anchor(genre: PassageGenre) -> None:
    """The explicit `none` loads as no anchor, and every other name as its record's numeral."""
    stated = [s["anchor"] for s in _doc(genre, "frame.yaml")["sections"]["value"]]
    loaded = [s.anchor for s in load_frame_rules(slice_name=genre.slice).sections]
    assert _NONE in stated and all((anchor is None) == (name == _NONE) for name, anchor in zip(stated, loaded,
                                                                                               strict=True))


@pytest.mark.parametrize("genre", each_genre())
def check_a_head_pool_names_exactly_the_drawn_metres(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    """G3: the head pool is per metre -- a key the metre pool does not draw refuses, and so does its silence on a
    drawn metre."""
    labels = [f"{beats}/{unit}" for beats, unit in load_frame_rules(slice_name=genre.slice).metres]
    assert _UNDRAWN not in labels
    for drop, add in ((None, _UNDRAWN), (labels[0], None)):
        doc = _doc(genre, "frame.yaml")
        pool = doc["pools"]["head"]
        pool.update({} if add is None else {add: copy.deepcopy(pool[labels[0]])})
        pool.pop(drop, None)
        _loaded_with(monkeypatch, "frame.yaml", doc)
        with pytest.raises(AssertionError, match="for exactly the metres the pool draws"):
            load_frame_rules(slice_name=genre.slice)
        load_frame_rules.cache_clear()


def _each_mandatory() -> list[object]:
    return [pytest.param(genre, name, path, id=f"{genre.stem}-{'.'.join(path)}") for genre in GENRES
            for name, path in _MANDATORY]


@pytest.mark.parametrize("genre, name, path", _each_mandatory())
def check_an_absent_mandatory_record_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, name: str,
                                             path: tuple[str, ...]) -> None:
    """P5, L031: every slice states each coordinate and voicing record; a silence would pick one for it."""
    doc = _doc(genre, name)
    del doc[path[0]]
    _loaded_with(monkeypatch, name, doc)
    with pytest.raises(AssertionError, match="is missing; the rule file must state it"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


def _each_departure_key() -> list[object]:
    return [pytest.param(genre, key, id=f"{genre.stem}-{key}") for genre in GENRES for key in ("near", "member")]


@pytest.mark.parametrize("genre, key", _each_departure_key())
def check_a_departure_bass_omitting_near_or_member_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch,
                                                           key: str) -> None:
    doc = _doc(genre, "passages.yaml")
    del doc["departure_bass"]["value"][key]
    _loaded_with(monkeypatch, "passages.yaml", doc)
    with pytest.raises(AssertionError, match="departure_bass is"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


def _each_unknown() -> list[object]:
    return [pytest.param(genre, name, path, value, match, id=f"{genre.stem}-{'.'.join(path)}-{value}")
            for genre in GENRES for name, path, value, match in _UNKNOWN]


@pytest.mark.parametrize("genre, name, path, value, match", _each_unknown())
def check_an_unknown_mandatory_value_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, name: str,
                                             path: tuple[str, ...], value: object, match: str) -> None:
    """A value the engine does not implement refuses at load, naming the ones it does."""
    doc = _doc(genre, name)
    record = doc[path[0]]
    target, key = (record, "value") if len(path) == 1 else (record["value"], path[1])
    target[key] = value
    _loaded_with(monkeypatch, name, doc)
    with pytest.raises(AssertionError, match=match):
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
    with pytest.raises(AssertionError, match="other is one of"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()
