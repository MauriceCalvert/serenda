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

# Two single-part players, then the keyboard with its foundation hand LAST: the loader refuses a foundation that is
# not the formation's last part, or not the last of its body's order (the parts core's K6). Part indices: c 0, d 1,
# a 2, b 3 -- the mutations below address a part by index, so each names the part it breaks.
_BASE: dict = {
    "schema": "formation", "name": "fx", "why": "a fixture",
    "parts": [
        {"name": "c", "body": "p1", "function": "line", "band": "own", "label": "alto",
         "home": {"kind": "band_centre", "half_width": 5}},
        {"name": "d", "body": "p2", "function": "line", "band": "own", "label": "tenor",
         "home": {"kind": "bound", "position": [0.3, 0.5], "half_width": 5}},
        {"name": "a", "body": "kb", "function": "line", "band": "body", "label": "soprano",
         "home": {"kind": "artefact_row", "row": "a"}},
        {"name": "b", "body": "kb", "function": "foundation", "band": "body", "label": "bass",
         "home": {"kind": "artefact_row", "row": "b"}},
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
    assert f.order_pairs() == ((2, 3),) and f.shared_home_pairs() == ((0, 1),) and f.foundation() == 3
    assert f.pair_class(2, 3) == PAIR_SHARED and f.pair_class(1, 2) == PAIR_DISTINCT


@pytest.mark.parametrize("path, value", [
    (("extra",), 1),                                                      # an unknown top key
    (("why",), _DELETE),                                                  # no provenance
    (("name",), "other"),                                                 # name is not the stem
    (("schema",), "formations"),                                          # wrong schema
    (("bodies", "kb", "order"), ["b"]),                                   # order omits a part of the body
    (("bodies", "kb", "order"), ["a", "b", "b"]),                         # order repeats a part
    (("bodies", "kb", "staves"), "triple"),                               # unknown staves
    (("bodies", "kb", "staff_of"), {"c": 1}),                             # staff_of names another body's part
    (("bodies", "kb", "hand_span"), 12),                                  # a ruled span on a 2-part body
    (("parts", 3, "function"), "line"),                                   # no foundation
    (("parts", 2, "function"), "foundation"),                             # two foundations
    (("parts", 2, "band"), "free"),                                       # unknown band
    (("parts", 2, "label"), ""),                                          # empty label
    (("parts", 2, "body"), "nowhere"),                                    # a body not declared
    (("parts", 0, "home"), {"kind": "band_centre"}),                      # centre-only home, no half_width
    (("parts", 2, "home"), {"kind": "artefact_row", "row": "a", "half_width": 3}),  # half_width on a row
    (("parts", 1, "home"), {"kind": "bound", "position": [0.6, 0.2], "half_width": 5}),  # low above high
    (("parts", 1, "home"), {"kind": "bound", "position": [0.3, 1.4], "half_width": 5}),  # outside [0, 1]
    (("parts", 1, "home"), {"kind": "mined", "half_width": 5}),           # mined with no artefact
    (("parts", 1, "home"), {"kind": "guessed", "half_width": 5}),         # unknown kind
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
    (("handoff_marks",), {"cross": 0.5}),                               # a mark outside the closed set
    (("handoff_marks",), {"echo": 0.6, "yield": 0.5}),                  # shares summing past 1
    (("handoff_marks",), {"entry": 0.05}),                              # an entry share, entry not a tacet cause
])
def check_a_formation_breaking_a_rule_is_refused(tmp_path: Path, path: tuple, value: object) -> None:
    with pytest.raises(AssertionError):
        load_formation("fx", _write(tmp_path, _mutated(path, value)))


def check_parts_of_one_body_must_be_contiguous(tmp_path: Path) -> None:
    """d between the keyboard's hands (c, a, d, b): the foundation is still last, so contiguity is what refuses."""
    data = copy.deepcopy(_BASE)
    data["parts"][1], data["parts"][2] = data["parts"][2], data["parts"][1]
    with pytest.raises(AssertionError, match="contiguous"):
        load_formation("fx", _write(tmp_path, data))


def check_a_foundation_that_is_not_the_last_part_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT (K6): the keyboard listed first (a, b, c, d) puts its foundation hand at part 1 of 4, though it
    is still the last of its body's order -- a close maps its lines onto the parts with the foundation last."""
    data = copy.deepcopy(_BASE)
    data["parts"] = data["parts"][2:] + data["parts"][:2]
    assert [p["name"] for p in data["parts"]] == ["a", "b", "c", "d"], "fixture did not move the keyboard first"
    with pytest.raises(AssertionError, match="must be the LAST part"):
        load_formation("fx", _write(tmp_path, data))


def check_a_foundation_not_last_in_its_body_s_order_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT (K6): the foundation is the last PART, but its body's order lists it first ([b, a]): the close
    order walks a body in its own order, so the foundation would not close last."""
    with pytest.raises(AssertionError, match="must be the LAST part"):
        load_formation("fx", _write(tmp_path, _mutated(("bodies", "kb", "order"), ["b", "a"])))


# ---- staff_of (nvoice_parts.md S10.6 item 90, 2026-10-07): a declared HOME staff per part of a one-body grand staff --

def _home(position: list[float]) -> dict:
    return {"kind": "bound", "position": position, "half_width": 5}


# One player's four parts on one grand body, foundation last: keyboard_4_hands's shape, staff_of {S, A} / {T, B}.
_ONE_BODY: dict = {
    "schema": "formation", "name": "fx", "why": "a fixture",
    "parts": [
        {"name": "s", "body": "kb", "function": "line", "band": "body", "label": "soprano", "home": _home([0.7, 0.8])},
        {"name": "a", "body": "kb", "function": "line", "band": "body", "label": "alto", "home": _home([0.6, 0.7])},
        {"name": "t", "body": "kb", "function": "line", "band": "body", "label": "tenor", "home": _home([0.4, 0.5])},
        {"name": "b", "body": "kb", "function": "foundation", "band": "body", "label": "bass",
         "home": _home([0.3, 0.4])},
    ],
    "bodies": {"kb": {"order": ["s", "a", "t", "b"], "hand_span": 12, "staves": "grand",
                      "staff_of": {"s": 1, "a": 1, "t": 2, "b": 2}}},
    "home_groups": [], "eligible": ["s", "a", "t", "b"],
    "presence": {"tacet_causes": ["solo"], "silent_bar_share": None},
    "fusion_max_bars": 1, "collision_max_beats": 1,
}


def check_a_one_body_grand_staff_declaring_every_part_s_staff_loads(tmp_path: Path) -> None:
    f = load_formation("fx", _write(tmp_path, _ONE_BODY))
    assert f.bodies[0].staff_of == (("s", 1), ("a", 1), ("t", 2), ("b", 2))


def check_keyboard_4_hands_declares_soprano_alto_upper_and_tenor_bass_lower() -> None:
    """R18's {S, A} / {T, B}: the one shipped `staff_of`; every other formation's stays empty (byte-identical)."""
    hands = load_formation("keyboard_4_hands")
    assert hands.bodies[0].staff_of == (("soprano", 1), ("alto", 1), ("tenor", 2), ("bass", 2))
    others = [p.stem for p in FORMATIONS_DIR.glob("*.yaml")
              if not p.stem.startswith("_") and p.stem != hands.name]
    assert others and all(not b.staff_of for stem in others for b in load_formation(stem).bodies)


@pytest.mark.parametrize("staff_of, match", [
    ({"s": 1, "a": 1, "t": 2, "x": 2}, "staff_of"),                    # names a part the body does not hold
    ({"s": 0, "a": 1, "t": 2, "b": 2}, "staff 1 .upper. or 2"),        # a staff below 1
    ({"s": 1, "a": 1, "t": 2, "b": 3}, "staff 1 .upper. or 2"),        # a third staff on a grand staff
    ({"s": 1, "a": 1}, "names every part"),                             # partial
    ({"s": 1, "a": 2, "t": 1, "b": 2}, "never climbs back up"),         # climbs back up a staff down the order
    ({"s": 1, "a": 2, "t": 2, "b": 2}, "at most 2 parts"),              # three natives on the lower staff
])
def check_a_bad_staff_of_is_refused(tmp_path: Path, staff_of: dict, match: str) -> None:
    data = copy.deepcopy(_ONE_BODY)
    data["bodies"]["kb"]["staff_of"] = staff_of
    with pytest.raises(AssertionError, match=match):
        load_formation("fx", _write(tmp_path, data))


def check_staff_of_on_a_one_staff_body_is_refused(tmp_path: Path) -> None:
    data = copy.deepcopy(_ONE_BODY)
    data["bodies"]["kb"]["staves"] = "one"
    with pytest.raises(AssertionError, match="only body, on a grand staff"):
        load_formation("fx", _write(tmp_path, data))


def check_staff_of_on_one_body_of_several_is_refused(tmp_path: Path) -> None:
    """_BASE's keyboard is one of three bodies: a grand staff engraves ONE body (`staff_layout.config_for`), so a
    `staff_of` there would never be read."""
    with pytest.raises(AssertionError, match="only body, on a grand staff"):
        load_formation("fx", _write(tmp_path, _mutated(("bodies", "kb", "staff_of"), {"a": 1, "b": 2})))


def check_a_part_outside_eligible_is_refused(tmp_path: Path) -> None:
    """Nothing composes a part outside `eligible` since the accompany stage's deletion (2026-10-07): part d left out
    would be silent."""
    with pytest.raises(AssertionError, match=r"parts \['d'\] are outside `eligible`"):
        load_formation("fx", _write(tmp_path, _mutated(("eligible",), ["a", "b", "c"])))


def check_the_retired_part_and_formation_keys_are_refused(tmp_path: Path) -> None:
    """`accompany` (a part's producer) and `eligible_ruling` went with the accompany stage: either is an unknown key."""
    data = copy.deepcopy(_BASE)
    data["parts"][1]["accompany"] = "walk"
    with pytest.raises(AssertionError):
        load_formation("fx", _write(tmp_path, data))
    with pytest.raises(AssertionError):
        load_formation("fx", _write(tmp_path, {**copy.deepcopy(_BASE), "eligible_ruling": "operator: d never leads"}))


@pytest.mark.parametrize("stem", ["../fx", "a/b", "a\\b", "..", ".", ".hidden"])
def check_a_stem_that_is_not_one_path_component_is_refused(tmp_path: Path, stem: str) -> None:
    with pytest.raises(AssertionError):
        load_formation(stem, tmp_path)


@pytest.mark.parametrize("stem", sorted(p.stem for p in FORMATIONS_DIR.glob("*.yaml") if not p.stem.startswith("_")))
def check_every_shipped_formation_loads(stem: str) -> None:
    f = load_formation(stem)
    # K0's formations restate today's scoring with no home group; T1b's trio_sonata is the first formation that
    # plans one (its two equal trebles, nvoice_parts.md S2.4 ex. 4) and nothing composes it before T2; O.0's
    # organ_trio the second (its two manuals, ex. 6), dark until O.1.
    groups = {g.members for g in f.home_groups}
    planned = {"trio_sonata": {("treble_1", "treble_2")}, "organ_trio": {("manual_1", "manual_2")}}
    assert f.name == stem and groups == planned.get(stem, set()), groups
    assert set(f.eligible) == {p.name for p in f.parts}


def check_close_one_body_is_stated_only_as_true(tmp_path: Path) -> None:
    """`close_one_body` (toccata_implement.md S4h.3): absent is false, `true` loads, anything else is refused."""
    assert load_formation("fx", _write(tmp_path, _BASE)).close_one_body is False
    assert load_formation("fx", _write(tmp_path, _mutated(("close_one_body",), True))).close_one_body is True
    for bad in (False, "true", 1):
        with pytest.raises(AssertionError, match="close_one_body"):
            load_formation("fx", _write(tmp_path, _mutated(("close_one_body",), bad)))


def check_only_the_woven_harpsichord_states_its_close_one_body() -> None:
    """The woven fugues' players on one harpsichord (four parts, and three since S6aa) close as one body; every other
    shipped formation keeps its row (a hand-spanned body is one body by its hands, `close_order.close_body_reach`)."""
    stated = sorted(p.stem for p in FORMATIONS_DIR.glob("*.yaml")
                    if not p.stem.startswith("_") and load_formation(p.stem).close_one_body)
    assert stated == ["keyboard_3_woven", "keyboard_4_woven"], stated


def check_the_keyboard_orders_its_hands_and_the_trio_does_not() -> None:
    keyboard, trio = load_formation("keyboard_3_rh"), load_formation("trio_3")
    assert keyboard.order_pairs() == ((0, 1), (1, 2)) and keyboard.pair_class(0, 2) == PAIR_SHARED
    assert trio.order_pairs() == () and trio.pair_class(0, 1) == PAIR_DISTINCT and trio.foundation() == 2


# ---- the owner selectors (nvoice_parts.md S4.1, K2): a texture preset names a part by selector ----------------

def check_the_first_part_in_order_is_part_zero_whatever_the_foundation(tmp_path: Path) -> None:
    """`first_in_order` is the formation's part order, never a runner or a register: part 0 on the fixture (a
    single-part player's line, whose foundation is the keyboard's hand at part 3) and on the trio (whose
    foundation is part 2)."""
    fixture, trio = load_formation("fx", _write(tmp_path, _BASE)), load_formation("trio_3")
    assert (fixture.first_in_order(), fixture.foundation()) == (0, 3)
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
