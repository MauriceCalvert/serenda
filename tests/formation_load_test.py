"""The formation loader and its rules (docs/Tier3_Design/nvoice_parts.md S2.2; build plan K0).

Must-reject first (E007): every rule of `common.formation_rules` and every exact-key gate of
`common.formation_load` refuses a fixture built to break it. Then every shipped formation loads, and the pair
queries answer as the design says (the one body test; order only within a body).
"""
from __future__ import annotations

import copy
import re
from pathlib import Path

import pytest
import yaml

from common.constants_formation import FORMATIONS_DIR, PAIR_DISTINCT, PAIR_SHARED
from common.formation_load import load_formation

_BASE: dict = {
    "schema": "formation", "name": "fx", "why": "a fixture",
    "parts": [
        {"name": "a", "body": "kb", "function": "line", "band": "body", "label": "soprano",
         "home": {"kind": "artefact_row", "row": "a"}},
        {"name": "b", "body": "kb", "function": "foundation", "band": "body", "label": "bass",
         "home": {"kind": "artefact_row", "row": "b"}},
        {"name": "c", "body": "p1", "function": "line", "band": "own", "label": "alto",
         "home": {"kind": "band_centre", "half_width": 5}},
        {"name": "d", "body": "p2", "function": "line", "band": "own", "label": "tenor",
         "home": {"kind": "bound", "position": [0.3, 0.5], "half_width": 5}},
    ],
    "bodies": {
        "kb": {"order": ["a", "b"], "hand_span": None, "staves": "grand", "staff_of": {}},
        "p1": {"order": ["c"], "hand_span": None, "staves": "one", "staff_of": {}},
        "p2": {"order": ["d"], "hand_span": None, "staves": "one", "staff_of": {}},
    },
    "home_groups": [{"members": ["c", "d"], "max_gap": {"kind": "bound", "semitones": 5}}],
    "eligible": ["a", "b", "c", "d"],
    "presence": {"tacet_causes": ["solo"], "silent_bar_share": None},
    "fusion_max_bars": 1, "collision_max_beats": 1,
}


def _write(tmp: Path, data: dict, stem: str = "fx") -> Path:
    (tmp / f"{stem}.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return tmp


def _mutated(path: tuple, value: object) -> dict:
    data = copy.deepcopy(_BASE)
    node = data
    for key in path[:-1]:
        node = node[key]
    if value is _DELETE:
        del node[path[-1]]
    else:
        node[path[-1]] = value
    return data


_DELETE = object()


def check_the_fixture_itself_loads(tmp_path: Path) -> None:
    f = load_formation("fx", _write(tmp_path, _BASE))
    assert f.order_pairs() == ((0, 1),) and f.shared_home_pairs() == ((2, 3),) and f.foundation() == 1
    assert f.pair_class(0, 1) == PAIR_SHARED and f.pair_class(1, 2) == PAIR_DISTINCT


@pytest.mark.parametrize("path, value", [
    (("extra",), 1),                                                      # an unknown top key
    (("why",), _DELETE),                                                  # no provenance
    (("name",), "other"),                                                 # name is not the stem
    (("schema",), "formations"),                                          # wrong schema
    (("bodies", "kb", "order"), ["a"]),                                   # order omits a part of the body
    (("bodies", "kb", "order"), ["a", "b", "b"]),                         # order repeats a part
    (("bodies", "kb", "staves"), "triple"),                               # unknown staves
    (("bodies", "kb", "staff_of"), {"c": 1}),                             # staff_of names another body's part
    (("bodies", "kb", "hand_span"), 12),                                  # a ruled span on a 2-part body
    (("parts", 1, "function"), "line"),                                   # no foundation
    (("parts", 0, "function"), "foundation"),                             # two foundations
    (("parts", 0, "band"), "free"),                                       # unknown band
    (("parts", 0, "label"), ""),                                          # empty label
    (("parts", 0, "body"), "nowhere"),                                    # a body not declared
    (("parts", 2, "home"), {"kind": "band_centre"}),                      # centre-only home, no half_width
    (("parts", 0, "home"), {"kind": "artefact_row", "row": "a", "half_width": 3}),  # half_width on a row
    (("parts", 3, "home"), {"kind": "bound", "position": [0.6, 0.2], "half_width": 5}),  # low above high
    (("parts", 3, "home"), {"kind": "bound", "position": [0.3, 1.4], "half_width": 5}),  # outside [0, 1]
    (("parts", 3, "home"), {"kind": "mined", "half_width": 5}),           # mined with no artefact
    (("parts", 3, "home"), {"kind": "guessed", "half_width": 5}),         # unknown kind
    (("home_groups",), [{"members": ["a", "b"], "max_gap": {"kind": "bound", "semitones": 5}}]),  # one body
    (("home_groups",), [{"members": ["c"], "max_gap": {"kind": "bound", "semitones": 5}}]),        # one member
    (("home_groups",), [{"members": ["c", "d"], "max_gap": {"kind": "bound", "semitones": 5}},
                        {"members": ["a", "d"], "max_gap": {"kind": "bound", "semitones": 5}}]),   # d in two
    (("home_groups", 0, "max_gap"), {"kind": "bound"}),                   # a bound gap with no semitones
    (("home_groups", 0, "max_gap"), {"kind": "mined", "semitones": 5}),  # a mined gap with no artefact
    (("eligible",), ["a", "b", "c"]),                                     # a part left out, no ruling
    (("presence", "tacet_causes"), ["whim"]),                             # an unknown tacet cause
    (("fusion_max_bars",), 0),                                            # a veto bound below 1
    (("collision_max_beats",), True),                                     # a bool is not an int
])
def check_a_formation_breaking_a_rule_is_refused(tmp_path: Path, path: tuple, value: object) -> None:
    with pytest.raises(AssertionError):
        load_formation("fx", _write(tmp_path, _mutated(path, value)))


def check_parts_of_one_body_must_be_contiguous(tmp_path: Path) -> None:
    data = copy.deepcopy(_BASE)
    data["parts"][1], data["parts"][2] = data["parts"][2], data["parts"][1]
    with pytest.raises(AssertionError, match="contiguous"):
        load_formation("fx", _write(tmp_path, data))


def check_a_shorter_eligible_list_needs_a_named_ruling(tmp_path: Path) -> None:
    data = {**_mutated(("eligible",), ["a", "b", "c"]), "eligible_ruling": "operator 2026-01-01: d never leads"}
    assert load_formation("fx", _write(tmp_path, data)).eligible == ("a", "b", "c")


@pytest.mark.parametrize("stem", ["../fx", "a/b", "a\\b", "..", ".", ".hidden"])
def check_a_stem_that_is_not_one_path_component_is_refused(tmp_path: Path, stem: str) -> None:
    with pytest.raises(AssertionError):
        load_formation(stem, tmp_path)


@pytest.mark.parametrize("stem", sorted(p.stem for p in FORMATIONS_DIR.glob("*.yaml") if not p.stem.startswith("_")))
def check_every_shipped_formation_loads(stem: str) -> None:
    f = load_formation(stem)
    assert f.name == stem and not f.home_groups, "K0's formations restate today's scoring: no home group"
    assert set(f.eligible) == {p.name for p in f.parts}


def check_the_keyboard_orders_its_hands_and_the_trio_does_not() -> None:
    keyboard, trio = load_formation("keyboard_3_rh"), load_formation("trio_3")
    assert keyboard.order_pairs() == ((0, 1), (1, 2)) and keyboard.pair_class(0, 2) == PAIR_SHARED
    assert trio.order_pairs() == () and trio.pair_class(0, 1) == PAIR_DISTINCT and trio.foundation() == 2


# ---- the owner selectors (nvoice_parts.md S4.1, K2): a texture preset names a part by selector ----------------

def check_the_first_part_in_order_is_part_zero_whatever_the_foundation(tmp_path: Path) -> None:
    """`first_in_order` is the formation's part order, never a runner or a register: part 0 on the fixture (whose
    foundation is part 1) and on the trio (whose foundation is part 2)."""
    fixture, trio = load_formation("fx", _write(tmp_path, _BASE)), load_formation("trio_3")
    assert (fixture.first_in_order(), fixture.foundation()) == (0, 1)
    assert (trio.first_in_order(), trio.foundation()) == (0, 2)


@pytest.mark.parametrize("stem, first, foundation", [("keyboard_2", 0, 1), ("duo_2", 0, 1), ("keyboard_3_rh", 0, 2),
                                                     ("trio_3", 0, 2)])
def check_select_resolves_each_selector_on_the_formations_own_data(stem: str, first: int, foundation: int) -> None:
    """Each selector names the part its query does: `first_in_order` the first part, `foundation` the one
    foundation -- the expected indices written by hand from the formation files."""
    f = load_formation(stem)
    assert (f.select("first_in_order"), f.select("foundation")) == (first, foundation), stem


@pytest.mark.parametrize("selector", ["upper", "soprano", "bass", "middle", "", "First_In_Order"])
def check_select_refuses_a_selector_outside_the_closed_set(selector: str) -> None:
    """A part NAME, a role and a near-miss spelling are not selectors: refused by name, never guessed."""
    with pytest.raises(AssertionError, match=re.escape(f"owner selector {selector!r} is not one of")):
        load_formation("keyboard_2").select(selector)
