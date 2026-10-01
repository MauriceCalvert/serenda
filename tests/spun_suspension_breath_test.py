"""realizer.spun_suspension_breath (and its delegation in `realizer.spun_suspension.spin_bar_suspension`): the
suspension reads its phrase breath inside its own window step (the BR design's S5.4).

- its strikes are the role table's over its own (`window_strikes`): at a comma under the runner it holds the
  dominant root from P and lands on the tonic root at the landing;
- its ranked positions at a role onset are kept to the role, never the pitch just played;
- MUST REJECT a suspension leaning across the landing: a carried F3 that leans (re-struck against the runner's E5,
  resolving to E3) on the window's first strike WITHOUT a breath lands, under the breath, as one root to the release.
"""
from fractions import Fraction

from common.constants_breath import BREATH_ROLE_HOLD, BREATH_ROLE_LAND
from realizer.spun_support import HeldState
from realizer.spun_suspension import spin_bar_suspension
from realizer.spun_suspension_breath import suspension_onset, suspension_positions, suspension_roles
from tests.breath_window_fixture import C3, COMMA, G3, a_breath_window, a_touch

_F = Fraction
_W = (_F(3, 2), _F(2))
_V = (_F(1), _F(3, 2))
_E5 = ((_F(3, 2), _F(3, 8), 76, 3),)
_F3 = 24


def check_at_a_comma_the_suspension_holds_the_dominant_root_and_lands_on_the_tonic() -> None:
    touch = a_touch(kind=COMMA)
    v = a_breath_window(touch=touch, runner_above=True, base_pos=G3, bounds=_V,
                        runner_notes=((_F(1), _F(1, 2), 79, 5),))
    w = a_breath_window(touch=touch, runner_above=True, base_pos=C3, bounds=_W, runner_notes=_E5)
    hold, land = suspension_roles(window=v), suspension_roles(window=w)
    assert hold.onsets == (_F(1),) and hold.roles[_F(1)].kind == BREATH_ROLE_HOLD
    assert land.onsets == (_F(3, 2),) and land.roles[_F(3, 2)].kind == BREATH_ROLE_LAND
    onset, role = suspension_onset(table=land, window=w, j=0)
    assert role is land.roles[_F(3, 2)] and (onset.end, onset.strong, onset.states_root) == (_F(15, 8), True, True)
    notes, state = spin_bar_suspension(v, HeldState(prev_pos=None))
    assert notes == [(_F(1), _F(1, 2), 55, 5)] and state.prev_pos == G3


def check_a_role_onsets_positions_are_kept_to_the_role_never_the_pitch_just_played() -> None:
    w = a_breath_window(touch=a_touch(kind=COMMA), runner_above=True, base_pos=C3, bounds=_W, runner_notes=_E5)
    table = suspension_roles(window=w)
    onset, role = suspension_onset(table=table, window=w, j=0)
    assert suspension_positions(onset=onset, role=role, ranked=[21, 23, 28, 14], prev_pos=21) == [28, 14]
    assert suspension_positions(onset=onset, role=None, ranked=[23, 21], prev_pos=21) == [23, 21]


def check_the_suspension_never_leans_across_the_landing() -> None:
    plain = a_breath_window(touch=None, runner_above=True, base_pos=C3, bounds=_W, runner_notes=_E5)
    leaned, _ = spin_bar_suspension(plain, HeldState(prev_pos=_F3))
    assert [n[2] for n in leaned] == [53, 52], "the fixture's carried F3 must lean and resolve without a breath"
    breathing = a_breath_window(touch=a_touch(kind=COMMA), runner_above=True, base_pos=C3, bounds=_W,
                                runner_notes=_E5)
    landed, state = spin_bar_suspension(breathing, HeldState(prev_pos=_F3))
    assert len(landed) == 1 and landed[0][0] == _F(3, 2) and landed[0][0] + landed[0][1] == _F(15, 8)
    assert (state.prev_pos - C3) % 7 == 0 and landed[0][2] % 12 == 0
