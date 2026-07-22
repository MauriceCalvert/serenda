"""Falsifiable tests for the cell transformation vocabulary (planner.cell_transforms).

Each figure must be a real transform (never identity), preserve its declared dimension
(rhythm under pitch figures, intervals under duration figures), and reject a malformed
cell -- the reject fixtures make the guards falsifiable (E007), and the never-identity
checks are the negative-musical gate (E004: a figure returning its input is musically
inert, not a transformation).
"""

from fractions import Fraction

import pytest

from common.domain import GestureCell
from planner.cell_transforms import (
    augment_cell,
    diminish_cell,
    drop_anchor,
    invert_cell,
    lift_rest,
    ornament_cell,
    retrograde_cell,
    step_run,
    to_cell,
    to_pattern,
)

E = Fraction(1, 8)
# A 926-shaped reference cell: up a 4th, down a 3rd (levels 0, 3, 1), even eighths.
_CELL = GestureCell(intervals=(3, -2), durations=(E, E, E))


def _levels(cell: GestureCell) -> list[int]:
    out: list[int] = [0]
    for iv in cell.intervals:
        out.append(out[-1] + iv)
    return out


# --------------------------------------------------------------------------- #
# Converters
# --------------------------------------------------------------------------- #
def check_pattern_roundtrip() -> None:
    assert to_cell(pattern=to_pattern(cell=_CELL)) == _CELL


def check_converter_rejects_malformed_cell() -> None:
    bad = GestureCell(intervals=(3, -2), durations=(E, E))   # durations != intervals + 1
    with pytest.raises(AssertionError):
        to_pattern(cell=bad)


# --------------------------------------------------------------------------- #
# Pitch figures (rhythm preserved)
# --------------------------------------------------------------------------- #
def check_lift_rest_keeps_anchor_lifts_rest() -> None:
    lifted = lift_rest(cell=_CELL)
    assert _levels(lifted) == [0, 4, 2]          # anchor 0 kept; 3->4, 1->2
    assert lifted.durations == _CELL.durations   # rhythm untouched


def check_drop_anchor_drops_one_lifts_rest() -> None:
    dropped = drop_anchor(cell=_CELL)
    # Relative to the (dropped) anchor the rest sit a third wider: levels 0, 5, 3
    # == absolute (-1, 4, 2) rebased -- anchor down a step, rest up a step.
    assert _levels(dropped) == [0, 5, 3]
    assert dropped.durations == _CELL.durations


def check_invert_negates_and_is_involutive() -> None:
    inv = invert_cell(cell=_CELL)
    assert inv.intervals == (-3, 2)
    assert invert_cell(cell=inv) == _CELL


def check_retrograde_reverses() -> None:
    ret = retrograde_cell(cell=_CELL)
    assert _levels(ret) == [0, 2, -1]            # walk the reversed line: 1, 3, 0 rebased
    assert retrograde_cell(cell=ret).intervals == _CELL.intervals


def check_step_run_keeps_rhythm_steps_one_way() -> None:
    run = step_run(cell=_CELL, direction=-1)
    assert run.intervals == (-1, -1)
    assert run.durations == _CELL.durations
    with pytest.raises(AssertionError):
        step_run(cell=_CELL, direction=0)


# --------------------------------------------------------------------------- #
# Duration figures (intervals preserved)
# --------------------------------------------------------------------------- #
def check_augment_doubles_diminish_halves() -> None:
    assert augment_cell(cell=_CELL).durations == (E * 2, E * 2, E * 2)
    assert diminish_cell(cell=_CELL).durations == (E / 2, E / 2, E / 2)
    assert augment_cell(cell=_CELL).intervals == _CELL.intervals


def check_diminish_refuses_sub_grid() -> None:
    # A cell already at the 1/16 grid unit cannot halve (composed 32nds are illegal);
    # the guard must reject it and can_diminish must pre-report it.
    from planner.cell_transforms import can_diminish
    sixteenth = GestureCell(intervals=(1,), durations=(Fraction(1, 16), Fraction(1, 16)))
    assert not can_diminish(cell=sixteenth)
    with pytest.raises(AssertionError):
        diminish_cell(cell=sixteenth)


# --------------------------------------------------------------------------- #
# Ornament (derived from the source's opening note)
# --------------------------------------------------------------------------- #
def check_ornament_resolves_into_source_opening_duration() -> None:
    orn = ornament_cell(cell=_CELL)
    assert orn.intervals == (-1, 1)              # lower-neighbour mordent
    assert orn.durations[2] == _CELL.durations[0]
    # the mordent pair sits ON the composed 1/16 grid (32nds are humanisation-land)
    assert orn.durations[0] == Fraction(1, 16) and orn.durations[1] == Fraction(1, 16)


# --------------------------------------------------------------------------- #
# E004 negative-musical: a figure must never be the identity (musically inert)
# --------------------------------------------------------------------------- #
def check_pitch_figures_never_identity() -> None:
    for figure in (lift_rest, drop_anchor, invert_cell, retrograde_cell, ornament_cell):
        assert figure(cell=_CELL) != _CELL, f"{figure.__name__} returned its input unchanged"
    assert step_run(cell=_CELL, direction=-1) != _CELL
