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
