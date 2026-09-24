"""The SURFACE half of the passage rules and its loader (`docs/Tier3_Design/violin_prelude.md` S11.4, S11.9).

The committed `passages.yaml` loads its grain, figures, re-fits, heads, summit and last bar, and the frame's
sections each sound a passage or a gesture. Every invariant the surface relies on ships the input it must reject
(E007): a fall whose bass sounds twice or off slot 1; a pin cycle whose walker is off slot 1, whose pin moves
between beats, or whose one restated beat is keyed to a STOPPED pin (a literal rut P1 refuses); a cycle or a head
that does not fill its bars at the grain; a re-fit, resolution or last bar the surface does not implement; a
section sounding both or neither of a passage and a gesture; a span above the apex offset; and a head figure
breaking the Q4 class, which refuses where it is laid.
"""
from __future__ import annotations

import copy
from dataclasses import replace
from fractions import Fraction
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
from tests.solo_line_frame_fixtures import OPEN_STRINGS, SLICE, combination_draw, place
from tests.solo_line_passage_fixtures import first_walk, rules

_ROOT = Path(__file__).resolve().parents[1]
_PEDAL = (("walker", "pin", "other", "pin"),) * 3


def check_the_committed_surface_loads() -> None:
    surface = rules().surface
    assert surface.grain == Fraction(1, 16) and surface.summit_run == 7 and sorted(surface.heads) == [1, 2]
    assert surface.fall == (("bass", "top", "upper", "inner"), ("top", "upper", "inner", "upper"),
                            ("top", "inner", "upper", "inner"))
    assert surface.pins["open"] == _PEDAL and surface.pins["stopped"][1] == ("other", "pin", "walker", "pin")
    assert [len(surface.heads[h]) for h in (1, 2)] == [12, 24] and rules().span == 24
    assert [s.gesture for s in rules().sections if s.gesture] == ["head", "summit", "head", "final"]


@pytest.mark.parametrize("fall, match", [
    ((("bass", "top", "upper", "inner"), ("bass", "upper", "inner", "upper"), ("top", "inner", "upper", "inner")),
     "its bass ONCE, on slot 1"),
    ((("top", "bass", "upper", "inner"), ("top", "upper", "inner", "upper"), ("top", "inner", "upper", "inner")),
     "its bass ONCE, on slot 1"),
    ((("bass", "top", "upper", "upper"),) * 3, "every rank of")])
def check_a_fall_sounds_its_bass_once_on_slot_1(fall: tuple, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        replace(rules().surface, fall=fall)


@pytest.mark.parametrize("cycle, match", [
    ((("pin", "walker", "other", "pin"), ("other", "pin", "walker", "pin"), ("walker", "pin", "other", "pin")),
     "its walker on slot 1"),
    ((("walker", "pin", "other", "pin"), ("other", "walker", "pin", "pin"), ("walker", "pin", "other", "pin")),
     "SAME positions of every beat"),
    (_PEDAL, "restates one beat throughout")])
def check_a_stopped_pin_cycle_is_held_to_its_invariants(cycle: tuple, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        replace(rules().surface, pins={"open": _PEDAL, "stopped": cycle})


def _doc() -> dict:
    return yaml.safe_load((_ROOT / "data" / "grammars" / SLICE / "passages.yaml").read_text(encoding="utf-8"))


def _refused(monkeypatch: pytest.MonkeyPatch, doc: dict, match: str) -> None:
    """Load the surface with `passages.yaml` replaced by `doc`: it must refuse with `match`."""
    def read(*, slice_name: str, name: str) -> dict:
        return copy.deepcopy(doc) if name == "passages.yaml" else read_grammar(slice_name=slice_name, name=name)

    surface_rules.cache_clear()
    monkeypatch.setattr(solo_line_passage_rules, "read_grammar", read)
    with pytest.raises(AssertionError, match=match):
        surface_rules(slice_name=SLICE, metres=rules().metres)
    surface_rules.cache_clear()


def check_a_cycle_or_a_head_that_does_not_fill_its_bars_refuses(monkeypatch: pytest.MonkeyPatch) -> None:
    short = _doc()
    short["figures"]["fall"]["value"][2] = ["top", "inner", "upper"]
    _refused(monkeypatch, short, "does not fill a bar of 3/4")
    grain = _doc()
    grain["grain"]["value"] = [1, 8]
    _refused(monkeypatch, grain, "does not fill a bar of 3/4")
    head = _doc()
    head["head"][1]["value"] = head["head"][1]["value"][:-1]
    _refused(monkeypatch, head, "not 1 bar")


@pytest.mark.parametrize("path, value", [(("refit", "other"), "nearest"), (("refit", "fall"), "closest"),
                                         (("summit", "resolution"), "tonic"), (("final",), "fall")])
def check_a_rule_the_surface_does_not_implement_refuses(monkeypatch: pytest.MonkeyPatch, path: tuple, value: str) -> None:
    doc = _doc()
    node = doc
    for key in path:
        node = node[key]
    node["value"] = value
    _refused(monkeypatch, doc, "the rules the surface implements")


def check_a_section_sounds_a_passage_or_a_gesture_not_both() -> None:
    section = next(s for s in rules().sections if s.passage is not None)
    with pytest.raises(AssertionError, match="exactly one of them"):
        replace(section, gesture="head")
    with pytest.raises(AssertionError, match="exactly one of them"):
        replace(section, passage=None, bass=None)
    assert isinstance(section, FrameSection)


def check_the_span_lies_under_the_apex() -> None:
    with pytest.raises(AssertionError, match="at least the span"):
        replace(rules(), span=rules().apex_above + 1)


def check_a_head_breaking_the_opening_class_refuses_where_it_is_laid() -> None:
    plan = place(draw=combination_draw("major", "early", 1), home_key="B")
    grid = walk_grid(plan=plan.walk, walk=first_walk(plan), secondaries={},
                     key_journey=[(r.first_bar, r.key) for r in plan.walk.regions], cadences=[])[1]
    tonic_on_a_beat = ((0, 0), (1, 1), (1, 0), (2, 1), (2, 0), (3, 1), (3, 0), (4, 1), (6, 0), (5, 1), (5, 0), (6, 1))
    broken = replace(rules(), surface=replace(rules().surface, heads={**rules().surface.heads, 1: tonic_on_a_beat}))
    with pytest.raises(AssertionError, match=r"breaks Q4 condition\(s\) \[6\]"):
        passage_line(plan=plan, rules=broken, grid=grid, open_strings=OPEN_STRINGS)
    assert load_frame_rules(slice_name=SLICE).surface.heads[1] != tonic_on_a_beat
