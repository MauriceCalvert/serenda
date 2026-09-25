"""The SURFACE half of the passage rules and its loader (`docs/Tier3_Design/violin_prelude.md` S11.4, S11.9), for every
genre on the passage engine (the harness, `tests/solo_line_frame_fixtures.py`).

The committed `passages.yaml` loads its grain, figures, re-fits, heads, summit and last bar as the genre's expectation
file states them, and the frame's sections each sound a passage or a gesture. Every invariant the surface relies on
ships the input it must reject (E007): a fall whose bass sounds twice or off slot 1; a pin cycle whose walker is off
slot 1, whose pin moves between beats, or whose one restated beat is keyed to a STOPPED pin (a literal rut P1
refuses) -- cycles of the genre's metre, under each genre declaring `cycles`; a cycle or a head that does not fill
its bars at the grain (`fill`); a re-fit, resolution or last bar the surface does not implement; a section sounding
both or neither of a passage and a gesture; a span above the apex offset; and a head figure breaking the Q4 class,
which refuses where it is laid (`opening_head`).
"""
from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

from common.domain_frame_rules import FrameSection
from composition_model import solo_line_passage_rules
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_passage import passage_line
from composition_model.solo_line_passage_rules import surface_rules
from composition_model.solo_line_plan import walk_grid
from composition_model.solo_line_slice import read_grammar
from tests.solo_line_frame_fixtures import (GENRES, PassageGenre, combination_draw, cycle_of, declarers, declaring,
                                            each_genre, place, placement_of)
from tests.solo_line_passage_fixtures import first_walk, rules

_ROOT = Path(__file__).resolve().parents[1]
_CYCLE = frozenset({"cycle", "refuses"})
# A re-fit, resolution or last bar the surface does not implement: the passages.yaml record, and the value it takes.
_UNIMPLEMENTED = ((("refit", "other"), "nearest"), (("refit", "fall"), "closest"), (("summit", "resolution"), "tonic"),
                  (("final",), "fall"))


@pytest.mark.parametrize("genre", each_genre())
def check_the_committed_surface_loads(genre: PassageGenre) -> None:
    surface, expected = rules(genre).surface, genre.expected.surface
    assert surface.grain == expected.grain and surface.summit_run == expected.summit_run and {
        bars: len(figure) for bars, figure in surface.heads.items()} == dict(expected.heads)
    assert surface.fall == expected.fall
    assert surface.pins["open"] == expected.open_pin and surface.pins["stopped"][1] == expected.stopped_second_beat
    assert rules(genre).span == genre.expected.rules.span
    assert [s.gesture for s in rules(genre).sections if s.gesture] == list(genre.expected.rules.gestures)


def _each_cycle(kind: str, label: str) -> list[object]:
    """Each `must_reject.cycles` entry of `kind`, with the invariant it breaks; id `<stem>-<label><i>-<refuses>`."""
    params: list[object] = []
    for genre in declarers("cycles"):
        entries = genre.expected.must_reject["cycles"][kind]
        assert entries and all(isinstance(e, dict) and set(e) == _CYCLE for e in entries), (
            f"{genre.stem}: must_reject.cycles.{kind} lists entries of exactly {sorted(_CYCLE)}")
        params += [pytest.param(genre, cycle_of(e["cycle"]), e["refuses"], id=f"{genre.stem}-{label}{i}-{e['refuses']}")
                   for i, e in enumerate(entries)]
    return params


@pytest.mark.parametrize("genre, fall, match", _each_cycle("falls", "fall"))
def check_a_fall_sounds_its_bass_once_on_slot_1(genre: PassageGenre, fall: tuple, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        replace(rules(genre).surface, fall=fall)


@pytest.mark.parametrize("genre, cycle, match", _each_cycle("stopped", "cycle"))
def check_a_stopped_pin_cycle_is_held_to_its_invariants(genre: PassageGenre, cycle: tuple, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        replace(rules(genre).surface, pins={"open": genre.expected.surface.open_pin, "stopped": cycle})


def _doc(genre: PassageGenre) -> dict:
    return yaml.safe_load((_ROOT / "data" / "grammars" / genre.slice / "passages.yaml").read_text(encoding="utf-8"))


def _refused(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, doc: dict, match: str) -> None:
    """Load the surface with `passages.yaml` replaced by `doc`: it must refuse with `match`."""
    def read(*, slice_name: str, name: str) -> dict:
        return copy.deepcopy(doc) if name == "passages.yaml" else read_grammar(slice_name=slice_name, name=name)

    surface_rules.cache_clear()
    monkeypatch.setattr(solo_line_passage_rules, "read_grammar", read)
    with pytest.raises(AssertionError, match=match):
        surface_rules(slice_name=genre.slice, metres=rules(genre).metres)
    surface_rules.cache_clear()


@pytest.mark.parametrize("genre", declaring("fill"))
def check_a_cycle_or_a_head_that_does_not_fill_its_bars_refuses(genre: PassageGenre,
                                                                monkeypatch: pytest.MonkeyPatch) -> None:
    spec = genre.expected.must_reject["fill"]
    unfilled = f"does not fill a bar of {spec['metre']}"
    short = _doc(genre)
    short["figures"]["fall"]["value"][spec["fall_beat"] - 1] = list(spec["short"])
    _refused(genre, monkeypatch, short, unfilled)
    grain = _doc(genre)
    grain["grain"]["value"] = list(spec["grain"])
    _refused(genre, monkeypatch, grain, unfilled)
    head = _doc(genre)
    head["head"][spec["head"]]["value"] = head["head"][spec["head"]]["value"][:-1]
    _refused(genre, monkeypatch, head, f"not {spec['head']} bar")


def _each_unimplemented() -> list[object]:
    return [pytest.param(genre, path, value, id=f"{genre.stem}-path{i}-{value}") for genre in GENRES
            for i, (path, value) in enumerate(_UNIMPLEMENTED)]


@pytest.mark.parametrize("genre, path, value", _each_unimplemented())
def check_a_rule_the_surface_does_not_implement_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch,
                                                        path: tuple, value: str) -> None:
    doc = _doc(genre)
    node = doc
    for key in path:
        node = node[key]
    node["value"] = value
    _refused(genre, monkeypatch, doc, "the rules the surface implements")


@pytest.mark.parametrize("genre", each_genre())
def check_a_section_sounds_a_passage_or_a_gesture_not_both(genre: PassageGenre) -> None:
    section = next(s for s in rules(genre).sections if s.passage is not None)
    with pytest.raises(AssertionError, match="exactly one of them"):
        replace(section, gesture="head")
    with pytest.raises(AssertionError, match="exactly one of them"):
        replace(section, passage=None, bass=None)
    assert isinstance(section, FrameSection)


@pytest.mark.parametrize("genre", each_genre())
def check_the_span_lies_under_the_apex(genre: PassageGenre) -> None:
    with pytest.raises(AssertionError, match="at least the span"):
        replace(rules(genre), span=rules(genre).apex_above + 1)


@pytest.mark.parametrize("genre", declaring("opening_head"))
def check_a_head_breaking_the_opening_class_refuses_where_it_is_laid(genre: PassageGenre) -> None:
    spec = genre.expected.must_reject["opening_head"]
    key, combination = placement_of(spec["placement"])
    plan = place(genre, draw=combination_draw(genre, combination), home_key=key)
    grid = walk_grid(plan=plan.walk, walk=first_walk(genre, plan), secondaries={},
                     key_journey=[(r.first_bar, r.key) for r in plan.walk.regions], cadences=[])[1]
    tonic_on_a_beat = tuple(tuple(note) for note in spec["figure"])
    surface = rules(genre).surface
    broken = replace(rules(genre), surface=replace(surface, heads={**surface.heads, spec["head"]: tonic_on_a_beat}))
    with pytest.raises(AssertionError, match=r"breaks Q4 condition\(s\) \[6\]"):
        passage_line(plan=plan, rules=broken, grid=grid, open_strings=genre.open_strings)
    assert load_frame_rules(slice_name=genre.slice).surface.heads[spec["head"]] != tonic_on_a_beat
