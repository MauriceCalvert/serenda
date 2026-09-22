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


_ALWAYS = {"inv", "retro", "run+", "run-", "lift", "drop"}


def check_every_derivation_is_related_and_distinct() -> None:
    ds = derived_companions(head=_HEAD)
    names = [n for n, _c in ds]
    assert _ALWAYS <= set(names)
    assert all(c != _HEAD for _n, c in ds)
    assert all(c.durations == _HEAD.durations for n, c in ds if n != "retro" and not n.startswith("sub")), "rhythm kept"
    assert dict(ds)["retro"].durations == tuple(reversed(_HEAD.durations)), "the retrograde reverses the rhythm too"
    assert all(sum(c.durations) == sum(_HEAD.durations) for _n, c in ds), "the statement span kept"


def check_the_subdivision_pair_tracks_what_the_tail_can_legally_become() -> None:
    """`sub+`/`sub-` are offered when the head's LAST note halves into the vocabulary, and
    withheld when it does not -- `can_subdivide`'s contract, seen from the menu.

    `_HEAD` ends on a DOTTED QUAVER, which halves to 3/32. `VALID_DURATIONS` excludes that
    by a recorded decision ("the DOTTED semiquaver is deliberately still absent"), and
    `thematic_transform.can_diminish` refuses the identical case by name, citing #0195:
    *"STRICTER than `dur >= 1/8`: a dotted quaver (3/16) clears that bar and still halves
    to 3/32"*. This assertion used to demand the pair for `_HEAD` -- i.e. it required a
    derivation that emits a duration no note may carry."""
    assert _HEAD.durations[-1] == Fraction(3, 16), "premise: the head ends dotted"
    dotted = [n for n, _c in derived_companions(head=_HEAD)]
    assert not [n for n in dotted if n.startswith("sub")], (
        "a dotted-quaver tail halves to 3/32 and must not be offered for subdivision"
    )

    plain = GestureCell(intervals=(2, 3, -5, 2, 3),
                        durations=(Fraction(1, 16),) * 5 + (Fraction(1, 8),))
    offered = [n for n, _c in derived_companions(head=plain)]
    assert {"sub+", "sub-"} <= set(offered), (
        "a quaver tail halves to a semiquaver and MUST still be offered"
    )
    for name, cell in derived_companions(head=plain):
        if name.startswith("sub"):
            assert sum(cell.durations) == sum(plain.durations), "the statement span kept"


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


def check_phase_slots_alternate_from_the_head_across_the_piece() -> None:
    """The head/companion parity counts PHASES through the whole piece, not from the top of each
    ground (#0508). Here the first ground's three phases run HEAD, COMPANION, HEAD, and the second
    ground's single phase is the FOURTH phase, so it is a COMPANION."""
    slots = phase_figure_slots(grounds=[[(1, 5), (6, 4), (10, 6)], [(19, 3)]])
    assert [slots[b] for b in (1, 5, 6, 9, 10, 15, 19)] == [
        FIGURE_HEAD, FIGURE_HEAD, FIGURE_COMPANION, FIGURE_COMPANION, FIGURE_HEAD, FIGURE_HEAD,
        FIGURE_COMPANION]
    assert phase_figure_slots(grounds=[]) == {}


def check_a_ground_split_into_single_phase_grounds_still_gets_a_companion() -> None:
    """THE REJECT FIXTURE for the per-ground parity. A skipped climax or liquidation panel breaks
    one multi-phase ground into two single-phase grounds; the old per-ground restart made BOTH of
    them all-head, so the piece silently ran one figure end to end (2 of 30 drawn preludes). Counted
    across the piece, the second is a companion."""
    slots = phase_figure_slots(grounds=[[(1, 4)], [(9, 4)]])
    assert slots[1] == FIGURE_HEAD and slots[9] == FIGURE_COMPANION
