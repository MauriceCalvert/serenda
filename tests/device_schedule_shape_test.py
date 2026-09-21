"""The per-piece figure SHAPE draw (device_schedule_shape): the classifier bins the archetypes, the
feasible set is the pool's own admissible counts at the piece's currency, the draw is deterministic
and never names a shape with no admissible cell, and draw_cell ranks the preferred shape first.
"""
import random
from fractions import Fraction
from types import SimpleNamespace

import pytest

from common.domain import GestureCell
from composition_model.device_schedule_cells import draw_cell
from composition_model.device_schedule_shape import (
    SHAPE_ALTERNATION, SHAPE_ARPEGGIO, SHAPE_MIXED, SHAPE_SCALE,
    cell_shape, feasible_shapes, piece_shape, shape_first,
)

_16 = Fraction(1, 16)
_ARP = GestureCell(intervals=(2, 3, -5, 2, 3), durations=(_16,) * 5 + (Fraction(3, 16),))      # BWV 846
_ALT = GestureCell(intervals=(2, -2, 2, -3, 5, -5, 5, -6, 5, -5, 5, -7, 6, -6, 6), durations=(_16,) * 16)  # BWV 887
_SCALE = GestureCell(intervals=(1, 1, 1, -1, -1, 1, 1), durations=(_16,) * 8)
_MIXED = GestureCell(intervals=(3, 1, -2, 1, 2, -1, -4), durations=(_16,) * 8)


def check_the_classifier_bins_the_archetypes():
    assert cell_shape(_ARP) == SHAPE_ARPEGGIO
    assert cell_shape(_ALT) == SHAPE_ALTERNATION
    assert cell_shape(_SCALE) == SHAPE_SCALE
    assert cell_shape(_MIXED) == SHAPE_MIXED
    with pytest.raises(AssertionError):
        cell_shape(GestureCell(intervals=(), durations=(Fraction(1, 4),)))


def check_shape_first_is_a_stable_preference():
    # The ranking orders pool ROWS since #0507 (cell + its mined metre); the source metre plays no
    # part in a shape ranking, so one stands in for all of them here.
    rows = [((4, 4), c) for c in (_SCALE, _ALT, _ARP, _MIXED)]
    ordered = shape_first(rows, SHAPE_ALTERNATION)
    assert ordered[0][1] == _ALT and [c for _m, c in ordered[1:]] == [_SCALE, _ARP, _MIXED]


def _brief(seed: int, metre=(4, 4)):
    return SimpleNamespace(cell_source="mined", schedule_type="motion_preludes", seed=seed, metre=metre, genre="x")


def check_feasible_shapes_count_the_pools_admissible_cells_and_the_draw_never_names_an_empty_one():
    feasible = feasible_shapes(brief=_brief(1), seats=lambda c: True, metre=(4, 4), currency="16th")
    assert feasible[SHAPE_ARPEGGIO] > 0 and feasible[SHAPE_ALTERNATION] > 0 and feasible[SHAPE_SCALE] > 0
    drawn = {piece_shape(brief=_brief(s), feasible=feasible) for s in range(60)}
    assert drawn <= set(feasible) and len(drawn) >= 3, "every feasible shape is reachable across seeds"
    assert piece_shape(brief=_brief(7), feasible=feasible) == piece_shape(brief=_brief(7), feasible=feasible)
    with pytest.raises(AssertionError, match="no admissible cell"):
        piece_shape(brief=_brief(1), feasible=feasible.__class__())


def check_draw_cell_takes_the_preferred_shape_when_one_is_admissible():
    for seed in range(1, 16):
        cell = draw_cell(brief=_brief(seed), rng=random.Random(seed), seats=None,
                         prefer_currency="16th", prefer=lambda c: cell_shape(c) == SHAPE_ARPEGGIO)
        assert cell_shape(cell) == SHAPE_ARPEGGIO, f"seed {seed} drew a {cell_shape(cell)}"
