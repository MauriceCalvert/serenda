"""The struck support and its chord certification (planner.support_plan, realizer.realize_support;
docs/Tier3_Design/toccata.md S6d.2 item 5, S6d.3)."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.domain_support import Strike, SupportDraw, SupportPlan
from common.testing.dto_builders import a_grid, a_slot
from planner.support_plan import chord_members, member_options, plan_support, runner_value
from realizer.realize_support import certify

_W = Fraction(1)
_DRAW = SupportDraw(witness="W", bars=2, struck_per_bar=(2, 1), struck_sizes=(4, 4, 3),
                    runner_onsets_per_bar=(4, 16), runner_gap_min=2, runner_gap_max=18, runner_gap_median=7,
                    inner_value=Fraction(1, 8), runner_apex_at=0.44, runner_start_height=0.12)
_I = dict(local_key="Cm", numeral="i", root_pc=0, chord_pcs=frozenset({0, 3, 7}))
_V7 = dict(local_key="Cm", numeral="V7", function="D", root_pc=7, chord_pcs=frozenset({7, 11, 2, 5}),
           raised_natural_pcs=frozenset({10}))
_VV = dict(local_key="Cm", numeral="V/V", function="D", root_pc=2, chord_pcs=frozenset({2, 6, 9}),
           raised_natural_pcs=frozenset({5}))


def _grid():
    return a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1, 2), **_I),
                         a_slot(start=Fraction(1, 2), end=Fraction(1), **_V7),
                         a_slot(start=Fraction(1), end=Fraction(2), **_I)))


def _plan(**over):
    args = dict(draw=_DRAW, grid=_grid(), start_bar=1, bar=_W, bass_floor=41, bass_ceiling=55, reach=10,
                max_simultaneous=3, tonic_pc=0, with_members=True)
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


def check_chord_members_never_double_the_bass_and_stay_in_reach() -> None:
    for strike in _plan().strikes:
        assert all(m % 12 != strike.bass % 12 for m in strike.members)
        assert max((strike.bass,) + strike.members) - strike.bass <= 10
        assert len(strike.members) <= 2


def check_a_support_with_inner_parts_strikes_no_members() -> None:
    """S6e: where the support has inner parts its members are voices, never notes in the bass's voice."""
    assert all(not s.members for s in _plan(with_members=False).strikes)
    assert any(s.members for s in _plan().strikes)


def check_the_third_comes_first() -> None:
    assert chord_members(slot=a_slot(**_I), bass=48, count=1, reach=10) == (51,)


def check_a_member_is_never_a_seventh_nor_a_raised_natural() -> None:
    """V7 in C minor: B (raised) is the runner's, F (the seventh) is no member -- only D, the fifth, is left."""
    assert member_options(slot=a_slot(**_V7), bass=43, reach=10) == [50]
    assert member_options(slot=a_slot(**_VV), bass=50, reach=10) == [57], "V/V: F-sharp is raised, A is left"


def check_later_members_move_by_the_nearest_way() -> None:
    i_slot = a_slot(**_I)
    assert chord_members(slot=i_slot, bass=48, count=1, reach=10, before=(57,)) == (55,), (
        "after A3 the C-minor chord over C3 takes G3, the nearer of E-flat 3 and G3")


def _strikes() -> SupportPlan:
    return SupportPlan(draw=SupportDraw(witness="W", bars=1, struck_per_bar=(2,), struck_sizes=(4, 4),
                                        runner_onsets_per_bar=(2,), runner_gap_min=2, runner_gap_max=18, runner_gap_median=7,
                                        inner_value=Fraction(1, 4), runner_apex_at=0.5, runner_start_height=0.0),
                       strikes=(Strike(onset=Fraction(0), duration=Fraction(1, 2), bass=48, members=(51, 55)),
                                Strike(onset=Fraction(1, 2), duration=Fraction(1, 2), bass=43, members=(47, 53))),
                       values=(Fraction(1, 2),))


def _runner(*pitches: int) -> list:
    return [(Fraction(i, 2), Fraction(1, 2), p, 0) for i, p in enumerate(pitches)]


def check_a_clean_member_is_kept() -> None:
    kept = certify(plan=_strikes(), runner=_runner(67, 62), compass=(29, 65))
    assert kept[0].members == (51, 55) and kept[1].members == (47, 53)


def check_a_member_within_a_whole_tone_of_the_runner_is_dropped() -> None:
    kept = certify(plan=_strikes(), runner=_runner(56, 65), compass=(29, 65))
    assert kept[0].members == (51,), "G3 under the runner's A-flat 3 is a semitone below it"


def check_a_member_out_of_the_hands_range_is_dropped() -> None:
    kept = certify(plan=_strikes(), runner=_runner(72, 72), compass=(29, 52))
    assert kept[0].members == (51,) and kept[1].members == (47,)


def check_a_parallel_fifth_into_a_member_is_dropped() -> None:
    plan = SupportPlan(draw=_strikes().draw, values=(Fraction(1, 2),), strikes=(
        Strike(onset=Fraction(0), duration=Fraction(1, 2), bass=48, members=(55,)),          # C3 + G3: a fifth
        Strike(onset=Fraction(1, 2), duration=Fraction(1, 2), bass=50, members=(57,))))      # D3 + A3: the fifth again
    kept = certify(plan=plan, runner=_runner(72, 74), compass=(29, 65))
    assert kept[0].members == (55,) and kept[1].members == ()


def check_overlapping_strikes_are_refused() -> None:
    with pytest.raises(AssertionError, match="overlap"):
        SupportPlan(draw=_strikes().draw, values=(Fraction(1, 2),), strikes=(
            Strike(onset=Fraction(0), duration=Fraction(1), bass=48, members=()),
            Strike(onset=Fraction(1, 2), duration=Fraction(1, 2), bass=43, members=())))
