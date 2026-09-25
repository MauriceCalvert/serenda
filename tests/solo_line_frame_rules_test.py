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
a section omitting its `timing`, `applied`, `anchor` or `lands` or naming no timing (L031), a head pool naming a metre
the metre pool does not draw or silent on one it does (G3), a pin order the placement does not implement, and each
MANDATORY record -- `dominant` (G4), `other` (G7), `spacing` (G5), `departure_bass` and its `near` and `member` (G8),
`pedal_holds` (C3, `cello_prelude_passage.md` S12) -- absent, or naming a value the engine does not implement; and
`pedal_holds` missing a `pedals` record or naming a key no `pedals` record is -- and, past the loader, TYPED rules
(`FrameRules`, as a doctored `replace` builds them) whose `pedal_holds` is silent on a pedal a section names.
`anchor: none` loads as a section with no anchor, and `lands: none` as one fixing no last bar.

The NAMED KEY REGIONS and `lands` (C2, `cello_prelude_passage.md` S5.4 G9, G10) refuse, each naming the fix: a
section opening a key no `keys` record states; a `keys` record no section opens; `keys` without `home`, or not a
mapping; a first section not opening `home`; a non-home key missing a mode or stating a stray one; an itinerary label
empty (`home`'s or another key's) or not a string; a `lands` naming no `anchors` record; a section's `anchor`,
`lands` or `keeps` naming an `anchors` record whose degree is not a numeral; and, in the LOADER, a
section that can be one bar long whose `anchor` and `lands` name different degrees (the head, drawn one bar long,
among them). Must accept: two consecutive regions of one key (the late `home` pin re-opens `home`).

The MIDDLE POOL (G11, `pools.middle`, per mode) refuses an option naming a role no section has, a section that
opens `home`, or one that sounds in only some of the drawn timings; an option's value not a list of role names (a
bare role, a nested list); an empty pool; duplicate options, as lists or as sets; an option naming a role twice; and a
stray key beside the modes. Must accept: a two-option pool loads per mode in the file's order, and a frame stating
none loads one empty option per mode.
"""
from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

from common.domain_frame_rules import HOME as _HOME
from composition_model import solo_line_frame_rules
from composition_model.solo_line_frame_records import checked
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_view import region_labels
from composition_model.solo_line_slice import read_grammar
from tests.solo_line_frame_fixtures import GENRES, PassageGenre, combination_draw, declarers, declaring, each_genre

_ROOT = Path(__file__).resolve().parents[1]
_FILES = ("frame.yaml", "passages.yaml")
_BANDS = ("min", "max", "band")
_NONE = "none"                    # a section's stated `anchor` when its first bar keeps to no degree
_OMITTED = object()               # a section with no `anchor` key at all
_UNDRAWN = "5/4"                  # a metre label no pool draws
_OFF_SCALE = "VIII"               # a degree no numeral names
# The records every slice must state (P5), each by the file and top-level key that holds it.
_MANDATORY = (("frame.yaml", ("dominant",)), ("passages.yaml", ("other",)), ("passages.yaml", ("spacing",)),
              ("passages.yaml", ("departure_bass",)), ("frame.yaml", ("pedal_holds",)))
# A value of each mandatory record the engine does not implement: the file, the record (and key in its value), the
# value, and what the refusal names.
_UNKNOWN = (("frame.yaml", ("dominant",), "highest", "dominant is one of"),
            ("passages.yaml", ("spacing",), 0, "spacing is whole semitones, at least 1"),
            ("passages.yaml", ("spacing",), "wide", "spacing is whole semitones, at least 1"),
            ("passages.yaml", ("departure_bass", "near"), "high", "departure_bass.near is whole semitones"),
            ("passages.yaml", ("departure_bass", "member"), "root", "departure_bass.member one of"),
            ("frame.yaml", ("pedal_holds", "dominant"), "twice", "each pedal_holds rule is one of"))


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
    assert rules.timings == expected.timings and rules.middles == expected.middle
    assert [s.role for s in rules.sections] == list(expected.order)
    assert [s.role for s in rules.sections if s.timings == ("late",)] == list(expected.late)
    assert all(s.timings in expected.section_timings for s in rules.sections)
    assert [s.role for s in rules.sections if s.applied] == list(expected.applied)
    assert rules.passages.pin_degrees == expected.pin_degrees and rules.passages.walker_step == expected.walker_step


@pytest.mark.parametrize("genre", each_genre())
def check_the_mandatory_records_load_as_the_expectation_file_states(genre: PassageGenre) -> None:
    """The VALUE each slice states for its mandatory records (P5) -- the dominant coordinate (G4), the other rank
    (G7), the fall's spacing (G5), the departure's bass (G8) and each pedal's walk-hold rule (S12) -- as loaded: a wrong value is caught here, by name,
    not only through the census numbers it would move (Chaz, commit 5's review)."""
    rules, expected = load_frame_rules(slice_name=genre.slice), genre.expected.rules
    passages = rules.passages
    assert (rules.dominant, passages.other, passages.spacing) == (expected.dominant, expected.other, expected.spacing)
    assert {"near": passages.departure_near, "member": passages.departure_member} == dict(expected.departure_bass)
    assert dict(rules.pedal_holds) == dict(expected.pedal_holds)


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



def _each_pedal_hold_key() -> list[object]:
    return [pytest.param(genre, kind, id=f"{genre.stem}-{kind}") for genre in GENRES for kind in ("missing", "stray")]


@pytest.mark.parametrize("genre, kind", _each_pedal_hold_key())
def check_pedal_holds_naming_other_than_the_pedals_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch,
                                                           kind: str) -> None:
    """L031 (C3, S12): `pedal_holds` states one rule per `pedals` record, every pedal named and no other key -- a pedal
    left out (its guard would be picked by silence) and a key naming no pedal (a rule nothing reads) each refuse,
    naming the pedals."""
    doc = _doc(genre, "frame.yaml")
    rules = doc["pedal_holds"]["value"]
    assert set(rules) == set(doc["pedals"]), "the committed file names every pedal once"
    if kind == "missing":
        del rules[next(iter(doc["pedals"]))]
    else:
        rules["nowhere"] = "once"
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match="pedal_holds states exactly one walk-hold rule per `pedals` record"):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


@pytest.mark.parametrize("genre", each_genre())
def check_typed_rules_silent_on_a_sounding_pedal_refuse(genre: PassageGenre) -> None:
    """L031 (C3, S12) on the TYPED rules: `FrameRules` refuses a `pedal_holds` silent on a pedal one of its sections
    names. Rules no file stated -- the census builds its doctored ones by `replace` -- never pass the loader's check,
    so this invariant is what stands between them and `walk_guards`. Load-bearing: the dropped pedal is one a section
    sounds, and every other pedal keeps its committed rule."""
    committed = load_frame_rules(slice_name=genre.slice)
    named = next(s.pedal.name for s in committed.sections if s.pedal is not None)
    silent = {name: rule for name, rule in committed.pedal_holds.items() if name != named}
    assert named in committed.pedal_holds and len(silent) == len(committed.pedal_holds) - 1
    with pytest.raises(AssertionError, match="but the sections name the pedals"):
        replace(committed, pedal_holds=silent)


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


# ------------------------------------------------------------------------------------------ key regions and `lands`
def _rows(doc: dict) -> list[dict]:
    return doc["sections"]["value"]


def _refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, doc: dict, match: str) -> None:
    """The frame `doc` refuses at load, the refusal naming the fix."""
    _loaded_with(monkeypatch, "frame.yaml", doc)
    with pytest.raises(AssertionError, match=match):
        load_frame_rules(slice_name=genre.slice)
    load_frame_rules.cache_clear()


def _other_key(doc: dict) -> str:
    """A key region the committed frame states beside `home` (both genres state `departure`)."""
    return next(name for name in doc["keys"] if name != _HOME)


@pytest.mark.parametrize("genre", each_genre())
def check_a_section_opening_a_key_no_record_states_refuses(genre: PassageGenre,
                                                           monkeypatch: pytest.MonkeyPatch) -> None:
    """Named key regions (`cello_prelude_passage.md` S5.4 G9): a section's `opens` names a `keys` record, so a name the
    file does not state refuses, naming what is stated and what is opened."""
    doc = _doc(genre, "frame.yaml")
    next(row for row in _rows(doc) if row.get("opens") not in (None, _HOME))["opens"] = "nowhere"
    _refuses(genre, monkeypatch, doc, "every key a section opens is stated")


@pytest.mark.parametrize("genre", each_genre())
def check_a_key_no_section_opens_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "frame.yaml")
    doc["keys"]["stray"] = copy.deepcopy(doc["keys"][_other_key(doc)])
    _refuses(genre, monkeypatch, doc, "every key stated is opened")


@pytest.mark.parametrize("genre", each_genre())
def check_keys_without_home_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "frame.yaml")
    del doc["keys"][_HOME]
    _refuses(genre, monkeypatch, doc, f"`{_HOME}` among them")


@pytest.mark.parametrize("genre", each_genre())
def check_a_first_section_not_opening_home_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "frame.yaml")
    _rows(doc)[0]["opens"] = _other_key(doc)
    _refuses(genre, monkeypatch, doc, f"the first section must open the `{_HOME}` key region")


@pytest.mark.parametrize("genre", each_genre())
def check_a_non_home_key_missing_a_mode_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "frame.yaml")
    del doc["keys"][_other_key(doc)]["minor"]
    _refuses(genre, monkeypatch, doc, "as one record per mode")


@pytest.mark.parametrize("genre", each_genre())
def check_a_non_home_key_stating_a_stray_mode_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    """A non-home key states EXACTLY the two modes: a third record beside them refuses as a missing one does (the
    loader reads a key by the modes, so nothing past it would see the stray)."""
    doc = _doc(genre, "frame.yaml")
    key = doc["keys"][_other_key(doc)]
    key["dorian"] = copy.deepcopy(key["minor"])
    _refuses(genre, monkeypatch, doc, "as one record per mode")


@pytest.mark.parametrize("genre", each_genre())
def check_a_keys_block_not_a_mapping_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    """`keys` maps each region's name to its record: the names written as a bare list refuse, naming the shape,
    rather than failing on the first lookup."""
    doc = _doc(genre, "frame.yaml")
    doc["keys"] = list(doc["keys"])
    _refuses(genre, monkeypatch, doc, "`keys` names the key regions the sections open")


def _each_bad_label() -> list[object]:
    return [pytest.param(genre, at_home, label, id=f"{genre.stem}-{'home' if at_home else 'other'}-{kind}")
            for genre in GENRES for at_home, kind, label in ((False, "empty", ""), (False, "number", 5),
                                                              (True, "empty", ""))]


@pytest.mark.parametrize("genre, at_home, label", _each_bad_label())
def check_a_key_label_not_a_named_label_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, at_home: bool,
                                                label: object) -> None:
    """Every key region's itinerary label, per mode, is a non-empty string: an empty label -- `home`'s or another
    key's -- or a number refuses at load, before a region could be laid with no key."""
    doc = _doc(genre, "frame.yaml")
    record = doc["keys"][_HOME] if at_home else doc["keys"][_other_key(doc)]["minor"]
    record["value"] = {**record["value"], "major": label} if at_home else label
    _refuses(genre, monkeypatch, doc, "each an itinerary label per mode")


@pytest.mark.parametrize("genre", each_genre())
def check_a_section_omitting_its_lands_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    """L031: `lands` fixes a section's last bar, a guard like `anchor` -- every committed section states it, and a
    section omitting it, or stating no name, refuses."""
    assert all("lands" in row for row in _rows(_doc(genre, "frame.yaml")))
    for lands in (_OMITTED, None):
        doc = _doc(genre, "frame.yaml")
        row = _rows(doc)[1]
        del row["lands"]
        row.update({} if lands is _OMITTED else {"lands": lands})
        _refuses(genre, monkeypatch, doc, "would decide the form by silence")


@pytest.mark.parametrize("genre", each_genre())
def check_a_lands_naming_no_anchor_record_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _doc(genre, "frame.yaml")
    _rows(doc)[1]["lands"] = "nowhere"
    _refuses(genre, monkeypatch, doc, r"`anchors\.nowhere` is missing; the rule file must state it")


def _each_degree_field() -> list[object]:
    return [pytest.param(genre, field, id=f"{genre.stem}-{field}") for genre in GENRES
            for field in ("anchor", "lands", "keeps")]


@pytest.mark.parametrize("genre, field", _each_degree_field())
def check_a_degree_not_a_numeral_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, field: str) -> None:
    """A section's `anchor`, `lands` and `keeps` each resolve through `anchors` to a numeral: an `anchors` record
    only that field names -- `off_scale`, `VIII`, a door of the file's own first ruling -- refuses at load, before a
    placement could look the degree up, the refusal naming the section, the field, the record and its value."""
    doc = _doc(genre, "frame.yaml")
    doc["anchors"]["off_scale"] = {"value": _OFF_SCALE, "door": "provisional", "ruled": next(iter(doc["rulings"]))}
    row = next(row for row in _rows(doc) if field in row)
    row[field] = "off_scale"
    _refuses(genre, monkeypatch, doc,
             rf"section {row['role']}'s `{field}` names anchors\.off_scale = '{_OFF_SCALE}', not one of NUMERALS")


def _two_degrees(doc: dict) -> tuple[str, str]:
    """Two `anchors` records naming different degrees."""
    records = doc["anchors"]
    first = next(iter(records))
    return first, next(name for name in records if records[name]["value"] != records[first]["value"])


@pytest.mark.parametrize("genre", each_genre())
def check_a_one_bar_section_fixing_two_degrees_refuses_at_load(genre: PassageGenre,
                                                               monkeypatch: pytest.MonkeyPatch) -> None:
    """A section one bar long -- a fixed length of 1, or the head when the pool draws a one-bar head -- has one bar
    for its `anchor` and its `lands`: the LOADER refuses the two naming different degrees, before any placement
    could let one silently override the other (Chaz, C2 critique S2.4). Must accept: the same record named twice."""
    rules = load_frame_rules(slice_name=genre.slice)
    one_bar = [i for i, s in enumerate(rules.sections) if s.bars == 1][0]
    head = [i for i, s in enumerate(rules.sections) if s.bars is None][0]
    assert any(1 in heads for heads in rules.heads.values()), "the pool draws a one-bar head"
    for index in (one_bar, head):
        doc = _doc(genre, "frame.yaml")
        first, second = _two_degrees(doc)
        _rows(doc)[index].update({"anchor": first, "lands": second})
        _refuses(genre, monkeypatch, doc, "can be one bar long")
        _rows(doc)[index]["lands"] = first
        _loaded_with(monkeypatch, "frame.yaml", doc)
        assert load_frame_rules(slice_name=genre.slice).sections[index].lands == (
            load_frame_rules(slice_name=genre.slice).sections[index].anchor)
        load_frame_rules.cache_clear()


@pytest.mark.parametrize("genre", each_genre())
def check_lands_none_is_a_section_fixing_no_last_bar(genre: PassageGenre) -> None:
    """The explicit `none` loads as no `lands`, and every other name as its `anchors` record's numeral."""
    doc = _doc(genre, "frame.yaml")
    loaded = load_frame_rules(slice_name=genre.slice).sections
    for row, section in zip(_rows(doc), loaded, strict=True):
        assert (section.lands is None) == (row["lands"] == _NONE)
        assert row["lands"] == _NONE or section.lands == doc["anchors"][row["lands"]]["value"]


@pytest.mark.parametrize("genre", each_genre())
def check_two_consecutive_regions_of_one_key_load(genre: PassageGenre) -> None:
    """Must accept: a later section re-opening the key a region already holds (the late `home` pin re-opens `home`)
    loads, and a late draw lays two consecutive regions with the home label."""
    rules = load_frame_rules(slice_name=genre.slice)
    late = next(c for c in genre.expected.combinations if c.timing == "late")
    labels = region_labels(draw=combination_draw(genre, late), rules=rules)
    assert labels[0] == labels[1] == rules.keys[_HOME][late.mode], labels


# ------------------------------------------------------------------------------------------ the middle pool (G11)
def _with_middle(genre: PassageGenre, options: dict[str, list[list[str]]]) -> dict:
    """The genre's frame stating `options` as its middle pool, each option a door of the file's first ruling."""
    doc = _doc(genre, "frame.yaml")
    door = {"door": "provisional", "ruled": next(iter(doc["rulings"]))}
    doc["pools"]["middle"] = {mode: [{"value": list(value), **door} for value in values]
                              for mode, values in options.items()}
    return doc


def _optional_role(genre: PassageGenre) -> str:
    """A section a middle may drop: M2 opens no key region and sounds in every timing, in both genres."""
    section = next(s for s in load_frame_rules(slice_name=genre.slice).sections if s.role == "M2")
    assert section.opens is None and set(section.timings) == {"early", "late"}, section
    return section.role


@pytest.mark.parametrize("genre", each_genre())
def check_a_middle_pool_loads_per_mode_and_no_pool_is_one_empty_option(genre: PassageGenre,
                                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    """Must accept (G11): a two-option pool loads per mode, in the file's order; a frame stating no `pools.middle`
    loads one empty option per mode, so every section sounds."""
    role = _optional_role(genre)
    _loaded_with(monkeypatch, "frame.yaml", _with_middle(genre, {"major": [[role], []], "minor": [[], [role]]}))
    assert load_frame_rules(slice_name=genre.slice).middles == {"major": ((role,), ()), "minor": ((), (role,))}
    bare = _doc(genre, "frame.yaml")
    bare["pools"].pop("middle", None)
    _loaded_with(monkeypatch, "frame.yaml", bare)
    assert load_frame_rules(slice_name=genre.slice).middles == {"major": ((),), "minor": ((),)}
    load_frame_rules.cache_clear()


def _each_bad_middle() -> list[object]:
    return [pytest.param(genre, kind, id=f"{genre.stem}-{kind}") for genre in GENRES
            for kind in ("unknown", "home", "empty", "duplicate", "reordered", "twice", "stray", "late_only", "bare",
                         "nested")]


@pytest.mark.parametrize("genre, kind", _each_bad_middle())
def check_a_middle_pool_off_its_law_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, kind: str) -> None:
    """Must reject (G11), each naming the fix: an option naming a role no section has; an option naming a section
    that opens `home` (the approach); an empty pool; duplicate options, as lists or as sets; an option naming a role
    twice; a stray key beside the modes; an option naming a section that opens no `home` region but sounds in only
    some drawn timings (M2 doctored to `timing: [late]`, so an early draw's middle would name a role it lacks); an
    option's value not a list of role names -- a bare role, or a list nesting one."""
    role = _optional_role(genre)
    sections = {s.role: s for s in load_frame_rules(slice_name=genre.slice).sections}
    approach, second = "approach", "M1"
    assert sections[approach].opens == _HOME and sections[second].opens not in (None, _HOME)
    options, match = {
        "unknown": ([["nowhere"], []], "not such sections"),
        "home": ([[approach], []], "not such sections"),
        "empty": ([], "lists a pool's options"),
        "duplicate": ([[role], [role]], "distinct options"),
        "reordered": ([[role, second], [second, role]], "distinct options"),
        "twice": ([[role, role], []], "none naming a role twice"),
        "stray": ([[role], []], "exactly"),
        "late_only": ([[role], []], "not such sections"),
        "bare": ([[role], []], "each option's value a list of section roles"),
        "nested": ([[[role]], []], "each option's value a list of section roles"),
    }[kind]
    doc = _with_middle(genre, {"major": options, "minor": [[role], []]})
    middle = doc["pools"]["middle"]
    middle.update({"dorian": copy.deepcopy(middle["minor"])} if kind == "stray" else {})
    middle["minor"][0].update({"value": role} if kind == "bare" else {})
    next(row for row in _rows(doc) if row["role"] == role).update({"timing": ["late"]} if kind == "late_only" else {})
    _refuses(genre, monkeypatch, doc, match)
