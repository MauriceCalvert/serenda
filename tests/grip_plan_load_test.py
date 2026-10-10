"""The grip table loader (G3d `docs/Tier3_Design/scarlatti_grips/design.md` S6.3, `planner.grip_plan_load`).

External data is faulty until proved otherwise: every level is checked by exact key set, every count is a count,
every row is consistent and anonymous, and every figure-plan cell with an eligible onset has its subsets entry.
"""
from __future__ import annotations

import copy
from fractions import Fraction

import pytest

from common.artefact_gates import unique_yaml
from common.constants import MINED_DIR
from planner.grip_plan_load import GRIP_PLAN_FILE, _covers, load_grip_plan, parse_grip_plan
from planner.grip_plan_lower_load import load_lower_texture, parse_lower_texture

_SLICE: str = "scarlatti_binary"
_METRE: tuple[int, int] = (3, 8)


def _raw() -> dict:
    path = MINED_DIR / _SLICE / GRIP_PLAN_FILE
    return unique_yaml(text=path.read_text(encoding="utf-8"), source=str(path))


def _parse(raw: dict):
    return parse_grip_plan(raw=raw, metre=_METRE, source="fixture")


def _metre(raw: dict) -> dict:
    return raw["metres"]["3/8"]


def check_the_mined_table_loads_and_covers_its_figure_plan() -> None:
    table = load_grip_plan(slice_name=_SLICE, metre=_METRE)
    assert (table.grid, table.shortest) == (Fraction(1, 8), Fraction(1, 8))
    assert len(table.upper.rows) == 16 and len(table.lower.rows) == 18          # R3's chord-using rows
    assert all(len(r.classes) == 3 for r in table.upper.rows) and all(not r.classes for r in table.lower.rows)
    assert table.upper.subsets[(Fraction(0), Fraction(1, 8), Fraction(1, 4))]
    assert table.lower.subsets[(Fraction(1, 8),)] == ()                         # never chorded: off the chain


@pytest.mark.parametrize("hand,key", [("upper", "rows"), ("lower", "shape_by_band"), ("upper", "interval_by_role"),
                                      ("lower", "shape_by_role_band"), ("lower", "rows_restrike")])
def check_a_missing_key_is_refused(hand: str, key: str) -> None:
    """REJECT: a hand block without one of its keys."""
    raw = _raw()
    del _metre(raw)[hand][key]
    with pytest.raises(AssertionError):
        _parse(raw)


def check_an_extra_key_is_refused() -> None:
    """REJECT: an undeclared key in a hand block."""
    raw = _raw()
    _metre(raw)["lower"]["restate"] = {"n": 1, "kept": 1}
    with pytest.raises(AssertionError, match="keys"):
        _parse(raw)


def check_a_negative_count_is_refused() -> None:
    """REJECT: a negative count in a style table."""
    raw = _raw()
    _metre(raw)["upper"]["interval_by_role"]["root"]["third"] = -1
    with pytest.raises(AssertionError, match="count"):
        _parse(raw)


def check_a_row_with_more_stay_hits_than_trials_is_refused() -> None:
    """REJECT: stay_hits > stay_n."""
    raw = _raw()
    row = _metre(raw)["upper"]["rows"][0]
    row[2] = row[1] + 1
    with pytest.raises(AssertionError, match="hits <= trials"):
        _parse(raw)


@pytest.mark.parametrize("extra", ["K 33", 33])
def check_a_row_carrying_a_movement_identifier_is_refused(extra: object) -> None:
    """REJECT (R10): a row is its counts and nothing else -- a K number appended, as text or as a number."""
    raw = _raw()
    _metre(raw)["lower"]["rows"][0] = [*_metre(raw)["lower"]["rows"][0], extra]
    with pytest.raises(AssertionError, match="no movement identifier"):
        _parse(raw)


def check_a_band_edge_off_the_class_definition_is_refused() -> None:
    """REJECT: the mined bands must be common.grip_classes' bands."""
    raw = _raw()
    _metre(raw)["lower"]["shape_by_band"]["edges"] = [48, 56, 60]
    with pytest.raises(AssertionError, match="class definition"):
        _parse(raw)


def check_a_figure_cell_without_its_subsets_entry_is_refused() -> None:
    """REJECT (coverage, no fallback): a figure-plan cell with an eligible onset and no subsets entry."""
    raw = copy.deepcopy(_raw())
    del _metre(raw)["upper"]["subsets"]["0,1/8,1/4"]
    table = _parse(raw)
    cells = (((Fraction(1, 8),) * 3, 10),)
    with pytest.raises(AssertionError, match="no grip subsets entry"):
        _covers(hand=table.upper, cells=cells, grid=table.grid, shortest=table.shortest, source="fixture")


def check_a_cell_with_no_eligible_onset_needs_no_entry() -> None:
    """Six 16ths have no eligible onset: no subsets entry is needed for them."""
    table = _parse(_raw())
    _covers(hand=table.upper, cells=(((Fraction(1, 16),) * 6, 3),), grid=table.grid, shortest=table.shortest,
            source="fixture")


# --- G3d.2: the lower-texture loader (planner.grip_plan_lower_load; design_g3d2.md S7) ------------------------------

def _texture(raw: dict):
    return parse_lower_texture(raw=raw, metre=_METRE, source="fixture")


def check_the_mined_lower_texture_loads_aligned_with_the_rows() -> None:
    """Both loaders read the one file; a [0, 0] re-strike row is NONE MEASURED (ruling G-2), not a rate of 0."""
    table, texture = load_grip_plan(slice_name=_SLICE, metre=_METRE), load_lower_texture(slice_name=_SLICE, metre=_METRE)
    assert len(texture.rows_longest) == len(texture.rows_restrike) == len(table.lower.rows) == 18
    assert texture.rows_restrike[0] is None and texture.rows_restrike[7] is None
    assert texture.rows_restrike[16].n == 17 and texture.rows_restrike[16].hits == 1
    assert texture.shape_by_role_band["third"]["48-54"]["triad_63"] == 12


def _set(raw: dict, path: tuple, value) -> dict:
    node = _metre(raw)["lower"]
    for k in path[:-1]:
        node = node[k]
    node[path[-1]] = value
    return raw


@pytest.mark.parametrize("path,why", [
    (("shape_by_role_band", "seventh"), "keys"),                       # a role missing
    (("shape_by_role_band", "root", "55-59"), "keys"),                 # a band missing
    (("shape_by_role_band", "root", "55-59", "triad_64"), "keys"),     # a shape missing
    (("class_keep", "sixth"), "keys"),                                 # a class missing
])
def check_a_lower_texture_missing_a_key_is_refused(path: tuple, why: str) -> None:
    """REJECT: exact keys ROLES x BANDS x LOWER_SHAPES, and the lower classes."""
    raw = _raw()
    node = _metre(raw)["lower"]
    for k in path[:-1]:
        node = node[k]
    del node[path[-1]]
    with pytest.raises(AssertionError, match=why):
        _texture(raw)


@pytest.mark.parametrize("path,value,why", [
    (("shape_by_role_band", "root", "55-59", "third"), 34, "not shape_by_band"),   # the role sums drift
    (("class_keep", "fifth", "kept"), 46, "kept <= n"),                              # kept > n (45)
    (("class_keep", "fifth", "into"), 50, "pairs into"),                             # sum(n) != sum(into)
    (("rows_longest",), [6] * 17, "one entry per row"),
    (("rows_restrike",), [[0, 0]] * 19, "one entry per row"),
])
def check_an_inconsistent_lower_texture_is_refused(path: tuple, value, why: str) -> None:
    """REJECT: the role table sums to shape_by_band; class_keep's counts cohere; the row lists align with rows."""
    with pytest.raises(AssertionError, match=why):
        _texture(_set(_raw(), path, value))


def check_two_equal_rows_are_refused_by_the_texture_loader() -> None:
    """REJECT (minor 5): the alignment is positional, so a duplicate row would make it ambiguous."""
    raw = _raw()
    _metre(raw)["lower"]["rows"][1] = list(_metre(raw)["lower"]["rows"][0])
    with pytest.raises(AssertionError, match="two equal rows"):
        _texture(raw)


@pytest.mark.parametrize("longest", [0, 2, 16])
def check_a_longest_passage_outside_its_row_s_bounds_is_refused(longest: int) -> None:
    """REJECT: row [24, 15, 10, 9, 5] has 15 grip bars in 5 passages, so its longest lies in [3, 15]."""
    raw = _raw()
    _metre(raw)["lower"]["rows_longest"][0] = longest
    with pytest.raises(AssertionError, match="grip bars"):
        _texture(raw)


@pytest.mark.parametrize("hit", [[3, 4], [16, 0]])
def check_a_restrike_count_outside_its_row_s_bounds_is_refused(hit: list[int]) -> None:
    """REJECT: re-struck <= bars <= the row's grip bars (15 for row 0)."""
    raw = _raw()
    _metre(raw)["lower"]["rows_restrike"][0] = hit
    with pytest.raises(AssertionError, match="re-struck <= bars"):
        _texture(raw)
