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
from common.constants import VALID_DURATIONS
from common.constants_duration import LEGAL_GRID
from planner.cell_transforms import (
    augment_cell,
    can_augment,
    can_diminish,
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
    # A cell already at the FINEST legal unit cannot halve (the half is off the grid); the
    # guard must reject it and can_diminish must pre-report it. The unit is read from
    # `LEGAL_GRID`, not spelled: this fixture said 1/16 and went stale the day the grid
    # became 1/32, at which point a 1/16 cell halves perfectly legally.
    finest = GestureCell(intervals=(1,), durations=(LEGAL_GRID, LEGAL_GRID))
    assert not can_diminish(cell=finest)
    with pytest.raises(AssertionError):
        diminish_cell(cell=finest)


def check_diminish_refuses_dotted_quaver() -> None:
    # #0195 reject fixture: a dotted quaver (3/16) clears the old ``dur >= 1/8``
    # bar and still halves to 3/32, which is not a legal duration. The old
    # guard passed this cell and the old snap returned 3/32 verbatim, which
    # score_source then refused. The vocabulary guard must reject it up front.
    dotted = GestureCell(
        intervals=(1,), durations=(Fraction(3, 16), Fraction(3, 16)),
    )
    assert Fraction(3, 16) >= Fraction(1, 8), "fixture must clear the OLD grid-floor bar"
    assert Fraction(3, 32) not in VALID_DURATIONS, "3/32 must not be a composed value"
    assert not can_diminish(cell=dotted)
    with pytest.raises(AssertionError):
        diminish_cell(cell=dotted)


def check_augment_refuses_leaving_the_vocabulary() -> None:
    # #0195 reject fixtures: doubling must never leave VALID_DURATIONS. A minim
    # would double to 1/1 and a dotted crotchet to 3/4 -- both cadence-only
    # broadenings, never composed values. The old snap returned them silently.
    for dur in (Fraction(1, 2), Fraction(3, 8)):
        cell = GestureCell(intervals=(1,), durations=(dur, dur))
        assert dur * 2 not in VALID_DURATIONS, f"{dur * 2} must not be a composed value"
        assert not can_augment(cell=cell)
        with pytest.raises(AssertionError):
            augment_cell(cell=cell)


def check_duration_guards_accept_what_they_should() -> None:
    # The guards must not be vacuously false: every legal halving and doubling
    # of the reference cell passes, and a mixed-duration cell is judged by its
    # worst member, not its first.
    assert can_diminish(cell=_CELL) and can_augment(cell=_CELL)
    mixed = GestureCell(
        intervals=(1,), durations=(Fraction(1, 4), Fraction(3, 16)),
    )
    assert not can_diminish(cell=mixed), "one off-grid halving must condemn the cell"
    # ... while the SAME cell augments legally (1/4 -> 1/2, 3/16 -> 3/8): the two
    # guards are independent, so neither may be inferred from the other.
    assert can_augment(cell=mixed)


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
