"""realizer.spun_seat_member: a fixed family's note at a breath's hold or landing, at its own seat (BR S5.4,
generalised at stage A3b, design S4.1).

It is the parallel shadow's selection (`spun_parallel_breath.shadow_seat`) named for any family: under the same window
and role it answers what the shadow answers. MUST REJECT: a carry; a landing that re-strikes the pitch just played
(never dodged by another octave, L025); a seat note out of compass.
"""
from fractions import Fraction

import pytest

from common.constants_breath import BREATH_ROLE_CARRY, BREATH_ROLE_LAND
from realizer.spun_breath import BreathRole
from realizer.spun_breath_segments import Segment
from realizer.spun_parallel_breath import shadow_breath_onset, shadow_seat
from realizer.spun_seat_member import seat_member
from tests.breath_window_fixture import C3, PLAIN, a_breath_window, a_touch

_F = Fraction
_W = (_F(3, 2), _F(2))
_C5 = ((_F(3, 2), _F(3, 8), 72, 1),)
_WHO = "the co-runner"


def _role(kind: str) -> BreathRole:
    return BreathRole(kind=kind, segment=Segment(start=_F(3, 2), end=_F(15, 8), kind=kind), end=_F(15, 8),
                      first=True, last=True, penult=False, chord=False)


def _onset(kind: str, compass: tuple[int, int] = (29, 89)):
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, bounds=_W, runner_notes=_C5,
                        compass=compass)
    return shadow_breath_onset(window=w, j=0, onsets=(_F(3, 2),), role=_role(kind))


def check_the_member_is_the_shadows_own_selection() -> None:
    onset = _onset(BREATH_ROLE_LAND)
    got = seat_member(onset=onset, role=_role(BREATH_ROLE_LAND), prev_pos=None, who=_WHO)
    assert got == shadow_seat(onset=onset, role=_role(BREATH_ROLE_LAND), prev_pos=None) == C3


def check_a_carry_is_refused() -> None:
    with pytest.raises(AssertionError, match="the co-runner v1 is asked to carry the phrase breath's approach rhythm"):
        seat_member(onset=_onset(BREATH_ROLE_CARRY), role=_role(BREATH_ROLE_CARRY), prev_pos=None, who=_WHO)


def check_a_re_strike_is_refused_never_re_octaved() -> None:
    with pytest.raises(AssertionError, match="a landing never re-strikes; no other octave may stand in"):
        seat_member(onset=_onset(BREATH_ROLE_LAND), role=_role(BREATH_ROLE_LAND), prev_pos=C3, who=_WHO)


def check_a_seat_out_of_compass_is_refused() -> None:
    with pytest.raises(AssertionError, match="outside its compass"):
        seat_member(onset=_onset(BREATH_ROLE_LAND, compass=(55, 89)), role=_role(BREATH_ROLE_LAND), prev_pos=None,
                    who=_WHO)
