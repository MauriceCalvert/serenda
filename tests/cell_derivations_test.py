"""The head's derivations (prelude break plan B2): every derivation differs from the head, keeps
its rhythm (the subdivided tail apart), is named by its verb both ways, and the per-phase slot map
alternates head / companion from the head.
"""
import random
from fractions import Fraction

import pytest

from common.domain import GestureCell
from device_schedule.device_schedule_figure_schedule import FIGURE_COMPANION_LABEL, cell_figure_label
from planner.cell_derivations import derivation_name, derived_companions, draw_derived_companion
from planner.figure_slot_schedule import FIGURE_COMPANION, FIGURE_HEAD, phase_figure_slots

_HEAD = GestureCell(intervals=(2, 3, -5, 2, 3), durations=(Fraction(1, 16),) * 5 + (Fraction(3, 16),))


def check_every_derivation_is_related_and_distinct() -> None:
    ds = derived_companions(head=_HEAD)
    names = [n for n, _c in ds]
    assert {"inv", "retro", "run+", "run-", "lift", "drop", "sub+", "sub-"} <= set(names)
    assert all(c != _HEAD for _n, c in ds)
    assert all(c.durations == _HEAD.durations for n, c in ds if n != "retro" and not n.startswith("sub")), "rhythm kept"
    assert dict(ds)["retro"].durations == tuple(reversed(_HEAD.durations)), "the retrograde reverses the rhythm too"
    assert all(sum(c.durations) == sum(_HEAD.durations) for _n, c in ds), "the statement span kept"


def check_a_symmetric_head_drops_the_derivation_that_equals_it() -> None:
    palindrome = GestureCell(intervals=(1, -1), durations=(Fraction(1, 8),) * 3)
    assert "retro" not in [n for n, _c in derived_companions(head=palindrome)]


def check_derivation_name_round_trips_and_the_label_names_the_verb() -> None:
    for name, cell in derived_companions(head=_HEAD):
        assert derivation_name(cell=cell, head=_HEAD) == name
        assert cell_figure_label(cell=cell, head=_HEAD) == f"F.subject~{name}"
    other = GestureCell(intervals=(1, 1, -2, 1), durations=(Fraction(1, 16),) * 5)
    assert derivation_name(cell=other, head=_HEAD) is None
    assert cell_figure_label(cell=other, head=_HEAD) == FIGURE_COMPANION_LABEL


def check_the_draw_takes_only_admissible_derivations_and_refuses_none() -> None:
    name, cell = draw_derived_companion(head=_HEAD, rng=random.Random(1), admits=lambda c: c.intervals[0] < 0)
    assert cell.intervals[0] < 0 and name in ("inv", "run-", "retro")
    with pytest.raises(AssertionError, match="no derivation"):
        draw_derived_companion(head=_HEAD, rng=random.Random(1), admits=lambda c: False)


def check_phase_slots_alternate_from_the_head_per_ground() -> None:
    slots = phase_figure_slots(grounds=[[(1, 5), (6, 4), (10, 6)], [(19, 3)]])
    assert [slots[b] for b in (1, 5, 6, 9, 10, 15, 19)] == [
        FIGURE_HEAD, FIGURE_HEAD, FIGURE_COMPANION, FIGURE_COMPANION, FIGURE_HEAD, FIGURE_HEAD, FIGURE_HEAD]
    assert phase_figure_slots(grounds=[]) == {}
