"""The figure plan: its table loader (planner.figure_plan_load), its draw (planner.figure_plan) and its domain type
(common.domain_figure_plan) -- scarlatti_genre.md S2.7, S4 G3. Must-reject fixtures for every rule."""
import copy
from fractions import Fraction

import pytest

from common.domain_figure_plan import FIGURE_FREE, FIGURE_RESTATE, FIGURE_ROLES, FIGURE_STATE, FigurePlan
from planner.figure_plan import draw_figure_plan, figure_plan_for_piece
from planner.figure_plan_load import load_figure_plan, parse_figure_plan

_STAMP: dict = {"schema": "canonical", "db_label": "scarlatti.db", "derivations": ["load@1.0.0@2026-10-08T00:00:00"]}
_E: str = "1/8"
_S: str = "1/16"


def _table() -> dict:
    """A consistent one-metre table: 10 restated pairs of 30, the rest split."""
    return {"corpus_stamp": dict(_STAMP), "metres": {"3/8": {
        "movements": 2,
        "tiers": {"exact": 4, "transposed": 1, "diatonic": 2, "contour": 3, "rhythm": 6, "new": 14},
        "chain": {"after_restated": {"n": 8, "restated": 5}, "after_other": {"n": 20, "restated": 4}},
        "shifts": {-1: 3, 0: 4, 2: 3},
        "recur": {"n": 20, "earlier": 12},
        "rhythm_kept": {"n": 20, "kept": 6},
        "cells": [{"cell": [_S] * 6, "n": 9}, {"cell": [_E] * 3, "n": 7}, {"cell": ["1/32"] * 12, "n": 5}],
        "lower_part": {"kept": {"n": 30, "kept": 17}, "cells": [{"cell": [_E] * 3, "n": 8}, {"cell": ["3/8"], "n": 5}]},
    }}}


def check_a_consistent_table_parses() -> None:
    t = parse_figure_plan(raw=_table(), metre=(3, 8), source="fixture")
    assert t.after_restated.p == 5 / 8 and t.recur.p == 12 / 20 and dict(t.shifts) == {-1: 3, 0: 4, 2: 3}
    assert t.cells[0] == ((Fraction(1, 16),) * 6, 9)


def _broken(path: tuple, value) -> dict:
    raw = copy.deepcopy(_table())
    node = raw
    for k in path[:-1]:
        node = node[k]
    if value is None:
        del node[path[-1]]
    else:
        node[path[-1]] = value
    return raw


@pytest.mark.parametrize("raw, metre, match", [
    (_table(), (3, 4), "no figure table for metre 3/4"),
    (_broken(("metres", "3/8", "shifts"), {0: 9}), (3, 8), "shifts for 10 restated"),
    (_broken(("metres", "3/8", "cells"), [{"cell": [_E, _E], "n": 3}]), (3, 8), "not a positive bar"),
    (_broken(("metres", "3/8", "recur"), {"n": 19, "earlier": 12}), (3, 8), "must agree"),
    (_broken(("metres", "3/8", "chain", "after_other"), {"n": 3, "restated": 4}), (3, 8), "restated <= n"),
    (_broken(("metres", "3/8", "extra"), 1), (3, 8), "extra"),
    (_broken(("metres", "3/8", "tiers"), None), (3, 8), "tiers"),
    (_broken(("metres", "3/8", "lower_part"), None), (3, 8), "lower_part"),
    (_broken(("metres", "3/8", "lower_part", "cells"), [{"cell": [_E], "n": 2}]), (3, 8), "not a positive bar"),
], ids=["unmeasured_metre", "shift_count", "short_cell", "recur_population", "share_over_n", "undeclared_key",
        "missing_tiers", "missing_lower_part", "short_lower_part_cell"])
def check_a_faulty_table_is_refused(raw: dict, metre: tuple[int, int], match: str) -> None:
    """MUST-REJECT: each fixture breaks exactly one rule of the table."""
    with pytest.raises(AssertionError, match=match):
        parse_figure_plan(raw=raw, metre=metre, source="fixture")


def check_the_draw_honours_its_contract() -> None:
    table = parse_figure_plan(raw=_table(), metre=(3, 8), source="fixture")
    plan = draw_figure_plan(table=table, total_bars=200, seed=7)
    assert plan == draw_figure_plan(table=table, total_bars=200, seed=7), "a pure function of the seed (A005)"
    assert plan != draw_figure_plan(table=table, total_bars=200, seed=8), "the seed varies the plan"
    assert plan.roles[0] == FIGURE_STATE and set(plan.roles) == FIGURE_ROLES
    assert all(min(c) >= Fraction(1, 16) for c in plan.cells), "the 32nd cell (a written ornament) is never drawn"
    assert set(plan.lower_cells) == {(Fraction(1, 8),) * 3, (Fraction(3, 8),)}, "the left hand draws its measured cells"
    shorter = parse_figure_plan(raw=_broken(("metres", "3/8", "lower_part", "kept"), {"n": 30, "kept": 0}),
                                metre=(3, 8), source="fixture")
    assert draw_figure_plan(table=shorter, total_bars=200, seed=7).cells == plan.cells, (
        "the left hand draws on its own stream: the right hand's plan does not move with it")
    for i, (role, cell, shift) in enumerate(zip(plan.roles, plan.cells, plan.shifts)):
        assert role != FIGURE_RESTATE or (cell == plan.cells[i - 1] and shift in (-1, 0, 2))
        assert role == FIGURE_RESTATE or shift == 0


def check_the_draw_refuses_a_table_with_no_sounding_cell() -> None:
    """MUST-REJECT: every measured cell below a 16th -- no rhythm the engine sounds."""
    raw = _broken(("metres", "3/8", "cells"), [{"cell": ["1/32"] * 12, "n": 5}])
    with pytest.raises(AssertionError, match="no measured right hand cell"):
        draw_figure_plan(table=parse_figure_plan(raw=raw, metre=(3, 8), source="fixture"), total_bars=4, seed=1)


_E8 = Fraction(1, 8)


@pytest.mark.parametrize("roles, cells, shifts, lh, match", [
    ((FIGURE_RESTATE,), ((_E8,) * 3,), (0,), ((_E8,) * 3,), "first bar"),
    ((FIGURE_STATE, FIGURE_RESTATE), ((_E8,) * 3, (Fraction(1, 4), _E8)), (0, 0), ((_E8,) * 3, (_E8,) * 3), "repeats the previous"),
    ((FIGURE_STATE, FIGURE_FREE), ((_E8,) * 3, (_E8,) * 3), (0, 2), ((_E8,) * 3, (_E8,) * 3), "carries shift"),
    ((FIGURE_STATE, FIGURE_FREE), ((_E8,) * 3, (_E8, _E8)), (0, 0), ((_E8,) * 3, (_E8,) * 3), "not a positive bar"),
    (("motif",), ((_E8,) * 3,), (0,), ((_E8,) * 3,), "unknown figure role"),
    ((FIGURE_STATE,), (), (0,), ((_E8,) * 3,), "one role, cell, shift"),
    ((FIGURE_STATE, FIGURE_FREE), ((_E8,) * 3, (_E8,) * 3), (0, 0), ((_E8,) * 3, (_E8,)), "left-hand cell"),
], ids=["restated_opening", "restate_new_rhythm", "shift_off_restate", "short_bar", "unknown_role", "ragged",
        "short_lower_part_bar"])
def check_a_faulty_figure_plan_is_refused(roles, cells, shifts, lh, match) -> None:
    """MUST-REJECT: the domain type refuses each broken plan at construction."""
    with pytest.raises(AssertionError, match=match):
        FigurePlan(roles=roles, cells=cells, shifts=shifts, lower_cells=lh)


def check_the_committed_table_draws_a_3_8_plan() -> None:
    """The committed table (tools/research/mine_keyboard_texture.py) loads for the genre's metre and draws."""
    assert load_figure_plan(slice_name="scarlatti_binary", metre=(3, 8)).after_restated.n > 0
    plan = figure_plan_for_piece(slice_name="scarlatti_binary", metre=(3, 8), total_bars=60, seed=1)
    assert all(sum(c, Fraction(0)) == Fraction(3, 8) for c in plan.cells)


@pytest.mark.parametrize("name", ["", "a/b", "..", "x\\y"])
def check_a_slice_name_that_is_a_path_is_refused(name: str) -> None:
    """MUST-REJECT: the slice names one folder under data/mined, never a path."""
    with pytest.raises(AssertionError, match="one slice folder"):
        load_figure_plan(slice_name=name, metre=(3, 8))
