"""A drawn SWELL's panel never diminishes (prelude break plan A3 REVISED, 2026-09-25): Bach's swells
hold the running note value, and the 32nd panel the diminution made was an operator-named fault. The
diminution machinery is KEPT for the far-point climax of a schedule type with no break grammar.
"""
from fractions import Fraction

from common.domain import GestureCell
from composition_model.device_schedule_climax import transform_block_cell
from planner.cell_transforms import diminish_cell

_CELL: GestureCell = GestureCell(intervals=(-1, 1, -3, 3, 2), durations=(Fraction(1, 16),) * 6)


def _panel(*, far_point: bool, peer_carries_lift: bool) -> GestureCell:
    return transform_block_cell(index=3, climax=3, liquidation=5, probe=_CELL,
                                peer_carries_lift=peer_carries_lift, far_point=far_point)


def check_a_swell_panel_keeps_the_running_note_value() -> None:
    assert _panel(far_point=False, peer_carries_lift=False) is _CELL, (
        "a held-support swell panel (seed 2366's D.sequence.down b20-22) must spin the plain cell")
    assert _panel(far_point=False, peer_carries_lift=True) is _CELL


def check_the_far_point_climax_still_diminishes() -> None:
    """The must-reject for an over-reach: deleting the diminution outright would silently remove the
    no-grammar default the design keeps (additive, never replacing)."""
    assert _panel(far_point=True, peer_carries_lift=False) == diminish_cell(cell=_CELL)
    assert _panel(far_point=True, peer_carries_lift=True) is _CELL, "the alternatives rule still holds"


def check_blocks_off_the_panel_are_untouched() -> None:
    for far_point in (True, False):
        assert transform_block_cell(index=2, climax=3, liquidation=5, probe=_CELL,
                                    peer_carries_lift=False, far_point=far_point) is _CELL
