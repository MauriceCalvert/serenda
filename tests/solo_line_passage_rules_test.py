"""The SURFACE half of the passage rules and its loader (`docs/Tier3_Design/violin_prelude.md` S11.4, S11.9), for every
genre on the passage engine (the harness, `tests/solo_line_frame_fixtures.py`).

The committed `passages.yaml` loads its grain, figures, re-fits, heads, summit and last bar -- per metre
(`cello_prelude_passage.md` S5.4 G1) -- as the genre's expectation file states them, and the frame's sections each
sound a passage or a gesture. Every invariant the surface relies on ships the input it must reject (E007): a fall
missing a rank, or whose bass breaks the clock -- slot 1 and every P slots after, nowhere else, P dividing the bar
(G2: V1's bass at slots 1 and 5 of 12, or on slot 2; G2's 16-slot bass at slots 1 and 5, or 1 and 7); a pin cycle
whose walker is off slot 1, whose pin moves between beats, or whose one restated beat is keyed to a STOPPED pin (a
literal rut P1 refuses) -- under each genre declaring `cycles`, which also names the fall the clock ADMITS by
decision, a bass on every beat of 3/4, and the loader loads it; a per-metre table naming a metre the frame's pool
does not draw, or silent on one it does; a cycle or a head that does not fill its bars at the grain (`fill`); a
re-fit, resolution or last bar the surface does not implement (`refit.fall: least_motion_fresh`, the name C3's study
gave a re-fit it never built, among them; `least_motion_fresh_entry` is the one C3 built, S12); a section sounding
both or neither of a passage and a gesture; a span above the apex offset; and a head figure breaking the Q4 class, which refuses where it is laid
(`opening_head`).
"""
from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

from common.domain_frame_rules import FrameSection
from common.domain_passage_rules import SurfaceRules
from composition_model import solo_line_passage_rules
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_passage import passage_line
from composition_model.solo_line_passage_rules import surface_rules
from composition_model.solo_line_slice import read_grammar
from composition_model.solo_line_walk_grid import walk_grid
from tests.solo_line_frame_fixtures import (GENRES, PassageGenre, combination_draw, cycle_of, declarers, declaring,
                                            each_genre, metre_of, place, placement_of)
from tests.solo_line_passage_fixtures import first_walk, rules

_ROOT = Path(__file__).resolve().parents[1]
_CYCLE = frozenset({"cycle", "refuses"})
# A re-fit, resolution or last bar the surface does not implement: the passages.yaml record, and the value it takes.
_UNIMPLEMENTED = ((("refit", "other"), "nearest"), (("refit", "fall"), "closest"), (("summit", "resolution"), "tonic"),
                  (("final",), "fall"), (("refit", "fall"), "least_motion_fresh"))   # the last: C3's R, never built
# The surface's PER-METRE tables (G1), each of which must name exactly the metres the frame's pool draws.
_PER_METRE = (("figures", "fall"), ("figures", "pin", "open"), ("figures", "pin", "stopped"), ("head",),
              ("summit", "run"))
_UNDRAWN = "5/4"                  # a metre label no pool draws: a key the pool does not draw must refuse
_PER_METRE_REFUSES = "for exactly the metres the pool draws"


@pytest.mark.parametrize("genre", each_genre())
def check_the_committed_surface_loads(genre: PassageGenre) -> None:
    surface, expected = rules(genre).surface, genre.expected.surface
    assert surface.grain == expected.grain and surface.summit_run == expected.summit_run and {
        metre: {bars: len(figure) for bars, figure in heads.items()} for metre, heads in surface.heads.items()} == (
        expected.heads)
    assert surface.fall == expected.fall
    assert surface.pins["open"] == expected.open_pin and {
        metre: cycle[1] for metre, cycle in surface.pins["stopped"].items()} == expected.stopped_second_beat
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
    """Every rank, and the bass clock (G2): the cycle filed under each of the genre's metres -- the type reads the
    clock over slots, so it refuses a cycle for its own fault whatever its bar."""
    with pytest.raises(AssertionError, match=match):
        replace(rules(genre).surface, fall={metre: fall for metre in rules(genre).surface.fall})


@pytest.mark.parametrize("genre", declaring("cycles"))
def check_the_clock_admits_a_bass_on_every_beat(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch) -> None:
    """G2's deliberate widening (S5.4, S9.1 S24): a fall with its bass on every beat -- P a beat -- is the clock's,
    and the loader loads it from the file as written."""
    spec = genre.expected.must_reject["cycles"]["admitted"]
    metre, cycle = metre_of(spec["metre"]), cycle_of(spec["cycle"])
    assert replace(rules(genre).surface, fall={**rules(genre).surface.fall, metre: cycle}).fall[metre] == cycle
    doc = _doc(genre)
    doc["figures"]["fall"][spec["metre"]]["value"] = [list(beat) for beat in cycle]
    assert _loaded(genre, monkeypatch, doc).fall[metre] == cycle


@pytest.mark.parametrize("genre, cycle, match", _each_cycle("stopped", "cycle"))
def check_a_stopped_pin_cycle_is_held_to_its_invariants(genre: PassageGenre, cycle: tuple, match: str) -> None:
    open_pin = genre.expected.surface.open_pin
    with pytest.raises(AssertionError, match=match):
        replace(rules(genre).surface, pins={"open": open_pin, "stopped": {metre: cycle for metre in open_pin}})


def _doc(genre: PassageGenre) -> dict:
    return yaml.safe_load((_ROOT / "data" / "grammars" / genre.slice / "passages.yaml").read_text(encoding="utf-8"))


def _patched(monkeypatch: pytest.MonkeyPatch, doc: dict) -> None:
    """The surface's loader reads `doc` for `passages.yaml`, every other file as committed."""
    def read(*, slice_name: str, name: str) -> dict:
        return copy.deepcopy(doc) if name == "passages.yaml" else read_grammar(slice_name=slice_name, name=name)

    surface_rules.cache_clear()
    monkeypatch.setattr(solo_line_passage_rules, "read_grammar", read)


def _refused(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, doc: dict, match: str) -> None:
    """Load the surface with `passages.yaml` replaced by `doc`: it must refuse with `match`."""
    _patched(monkeypatch, doc)
    with pytest.raises(AssertionError, match=match):
        surface_rules(slice_name=genre.slice, metres=rules(genre).metres)
    surface_rules.cache_clear()


def _loaded(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch, doc: dict) -> SurfaceRules:
    """Load the surface with `passages.yaml` replaced by `doc`: it must load."""
    _patched(monkeypatch, doc)
    surface = surface_rules(slice_name=genre.slice, metres=rules(genre).metres)
    surface_rules.cache_clear()
    return surface


def _each_table() -> list[object]:
    return [pytest.param(genre, path, id=f"{genre.stem}-{'.'.join(path)}") for genre in GENRES for path in _PER_METRE]


@pytest.mark.parametrize("genre, path", _each_table())
def check_a_per_metre_table_names_exactly_the_drawn_metres(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch,
                                                           path: tuple[str, ...]) -> None:
    """G1: a key the frame's pool does not draw refuses, and so does a pool metre the table is silent on."""
    assert _UNDRAWN not in {f"{beats}/{unit}" for beats, unit in rules(genre).metres}
    stray = _doc(genre)
    table = _node(stray, path)
    table[_UNDRAWN] = copy.deepcopy(next(iter(table.values())))
    _refused(genre, monkeypatch, stray, _PER_METRE_REFUSES)
    silent = _doc(genre)
    del _node(silent, path)[next(f"{beats}/{unit}" for beats, unit in rules(genre).metres)]
    _refused(genre, monkeypatch, silent, _PER_METRE_REFUSES)


def _node(doc: dict, path: tuple[str, ...]) -> dict:
    node = doc
    for key in path:
        node = node[key]
    return node


@pytest.mark.parametrize("genre", declaring("fill"))
def check_a_cycle_or_a_head_that_does_not_fill_its_bars_refuses(genre: PassageGenre,
                                                                monkeypatch: pytest.MonkeyPatch) -> None:
    spec = genre.expected.must_reject["fill"]
    metre = spec["metre"]
    unfilled = f"does not fill a bar of {metre}"
    short = _doc(genre)
    short["figures"]["fall"][metre]["value"][spec["fall_beat"] - 1] = list(spec["short"])
    _refused(genre, monkeypatch, short, unfilled)
    grain = _doc(genre)
    grain["grain"]["value"] = list(spec["grain"])
    _refused(genre, monkeypatch, grain, unfilled)
    head = _doc(genre)
    head["head"][metre][spec["head"]]["value"] = head["head"][metre][spec["head"]]["value"][:-1]
    _refused(genre, monkeypatch, head, f"not {spec['head']} bar")


def _each_unimplemented() -> list[object]:
    return [pytest.param(genre, path, value, id=f"{genre.stem}-path{i}-{value}") for genre in GENRES
            for i, (path, value) in enumerate(_UNIMPLEMENTED)]


@pytest.mark.parametrize("genre, path, value", _each_unimplemented())
def check_a_rule_the_surface_does_not_implement_refuses(genre: PassageGenre, monkeypatch: pytest.MonkeyPatch,
                                                        path: tuple, value: str) -> None:
    doc = _doc(genre)
    _node(doc, path)["value"] = value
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
    surface, metre = rules(genre).surface, plan.draw.metre
    heads = {**surface.heads, metre: {**surface.heads[metre], spec["head"]: tonic_on_a_beat}}
    broken = replace(rules(genre), surface=replace(surface, heads=heads))
    with pytest.raises(AssertionError, match=r"breaks Q4 condition\(s\) \[6\]"):
        passage_line(plan=plan, rules=broken, grid=grid, open_strings=genre.open_strings)
    assert load_frame_rules(slice_name=genre.slice).surface.heads[metre][spec["head"]] != tonic_on_a_beat
