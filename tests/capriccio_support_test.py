"""The struck support's plan (planner.support_plan; docs/Tier3_Design/toccata.md S6d.2 item 5, S6d.3): one strike per
harmony slot, its bass the slot's root, held to the next; the runner in one value. The two-part support's chord members
and their certification were deleted 2026-10-09 (every support carries inner parts, S6e)."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain_support import Strike, SupportDraw, SupportPlan
from common.testing.dto_builders import a_grid, a_slot
from planner.support_plan import bass_pitch, plan_support, runner_value

_W = Fraction(1)
_DRAW = SupportDraw(witness="W", bars=2, struck_per_bar=(2, 1), struck_sizes=(4, 4, 3),
                    runner_onsets_per_bar=(4, 16), runner_gap_min=2, runner_gap_max=18, runner_gap_median=7,
                    inner_value=Fraction(1, 8), runner_apex_at=0.44, runner_start_height=0.12)
_I = dict(local_key="Cm", numeral="i", root_pc=0, chord_pcs=frozenset({0, 3, 7}))
_V7 = dict(local_key="Cm", numeral="V7", function="D", root_pc=7, chord_pcs=frozenset({7, 11, 2, 5}),
           raised_natural_pcs=frozenset({10}))


def _grid():
    return a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1, 2), **_I),
                         a_slot(start=Fraction(1, 2), end=Fraction(1), **_V7),
                         a_slot(start=Fraction(1), end=Fraction(2), **_I)))


def _plan(**over):
    args = dict(draw=_DRAW, grid=_grid(), start_bar=1, bar=_W, bass_floor=41, bass_ceiling=55, tonic_pc=0)
    args.update(over)
    return plan_support(**args)


def check_a_runners_value_is_the_power_of_two_nearest_its_onsets() -> None:
    assert [runner_value(onsets=n, bar=_W) for n in (2, 3, 9, 16, 23)] == [
        Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 16), Fraction(1, 32)]


def check_the_support_strikes_once_per_slot_and_holds_to_the_next() -> None:
    plan = _plan()
    assert [(s.onset, s.duration) for s in plan.strikes] == [
        (Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1, 2)), (Fraction(1), Fraction(1))]
    assert plan.values == (Fraction(1, 8), Fraction(1, 8)), "one value for the span, from the MEAN onsets (10 a bar)"


def check_each_bass_is_its_slots_root_nearest_the_one_before() -> None:
    """C3 in the window's lowest octave, then G2 (nearer C3 than G3), then C3 again."""
    assert [s.bass for s in _plan().strikes] == [48, 43, 48]


def check_a_span_that_lands_nowhere_starts_nearest_the_bass_before() -> None:
    """The approach (S6h.3): its first strike sounds its slot's root next to *near*, not the tonic at the floor."""
    assert _plan(landing=False, near=53).strikes[0].bass == 48
    assert bass_pitch(pc=7, floor=41, ceiling=55, near=53) == 55


def check_a_bass_outside_its_window_is_refused() -> None:
    with pytest.raises(AssertionError, match="no pitch of class 6"):
        bass_pitch(pc=6, floor=43, ceiling=53, near=None)


def check_overlapping_strikes_are_refused() -> None:
    with pytest.raises(AssertionError, match="overlap"):
        SupportPlan(draw=_DRAW, values=(Fraction(1, 2), Fraction(1, 2)), strikes=(
            Strike(onset=Fraction(0), duration=Fraction(1), bass=48),
            Strike(onset=Fraction(1, 2), duration=Fraction(1, 2), bass=43)))
