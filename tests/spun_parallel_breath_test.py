"""realizer.spun_parallel_breath (and its delegation in `realizer.spun_parallel.spin_bar_parallel`): the parallel shadow
reads its phrase breath inside its own window step (the BR design's S5.4).

- over P it partners the runner's struck notes as today (the locked sixth);
- at a hold or a landing it takes the role's member at its OWN seat, root or third, in the seat's own octave only
  (L025): under a comma's landing on C5 the shadow lands on C3 at its seat, not on E4;
- MUST REJECT: a shadow landing on its locked sixth; a landing at its seat that would re-strike the pitch it just
  played (never dodged by another octave, L030); a shadow asked to carry the approach rhythm; a shadow whose seat
  note is out of compass.
"""
from fractions import Fraction

import pytest

from realizer.spun_breath import BreathRole
from common.constants_breath import BREATH_ROLE_CARRY, BREATH_ROLE_LAND
from realizer.spun_breath_segments import Segment
from realizer.spun_parallel import spin_bar_parallel
from realizer.spun_parallel_breath import shadow_breath_onset, shadow_roles, shadow_seat
from tests.breath_window_fixture import C3, COMMA, G3, PLAIN, a_breath_window, a_touch

_F = Fraction
_W = (_F(3, 2), _F(2))
_C5 = ((_F(3, 2), _F(3, 8), 72, 1),)


def _role(kind: str) -> BreathRole:
    return BreathRole(kind=kind, segment=Segment(start=_F(3, 2), end=_F(15, 8), kind=kind), end=_F(15, 8),
                      first=True, last=True, penult=False, chord=False)


def check_the_shadow_lands_at_its_own_seat_never_on_its_locked_sixth() -> None:
    plain = a_breath_window(touch=None, runner_above=True, base_pos=C3, bounds=_W, runner_notes=_C5)
    sixth, _ = spin_bar_parallel(plain, None)
    assert [n[2] for n in sixth] == [64], "without a breath the shadow partners C5 a sixth below"
    lands = a_breath_window(touch=a_touch(kind=COMMA), runner_above=True, base_pos=C3, bounds=_W, runner_notes=_C5)
    notes, last = spin_bar_parallel(lands, None)
    assert notes == [(_F(3, 2), _F(3, 8), 48, 1)] and last == C3


def check_the_shadow_holds_the_dominant_root_at_its_seat_over_p() -> None:
    v = a_breath_window(touch=a_touch(kind=COMMA), runner_above=True, base_pos=G3, bounds=(_F(1), _F(3, 2)),
                        runner_notes=((_F(1), _F(1, 8), 74, 2), (_F(9, 8), _F(1, 8), 71, 7)))
    table = shadow_roles(window=v, base=[_F(1), _F(9, 8)])
    assert table.onsets == (_F(1),)
    notes, _ = spin_bar_parallel(v, None)
    assert notes == [(_F(1), _F(1, 2), 55, 5)]


def check_the_seat_note_is_never_the_pitch_just_played() -> None:
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, bounds=_W, runner_notes=_C5)
    onset = shadow_breath_onset(window=w, j=0, onsets=(_F(3, 2),), role=_role(BREATH_ROLE_LAND))
    assert onset.end == _F(15, 8) and onset.strong
    assert shadow_seat(onset=onset, role=_role(BREATH_ROLE_LAND), prev_pos=None) == C3
    with pytest.raises(AssertionError, match="a landing never re-strikes; no other octave may stand in"):
        shadow_seat(onset=onset, role=_role(BREATH_ROLE_LAND), prev_pos=C3)   # must reject: L025, no octave dodge


def check_a_shadow_asked_to_carry_is_refused() -> None:
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, bounds=_W, runner_notes=_C5)
    onset = shadow_breath_onset(window=w, j=0, onsets=(_F(3, 2),), role=_role(BREATH_ROLE_CARRY))
    with pytest.raises(AssertionError, match="asked to carry the phrase breath's approach rhythm"):
        shadow_seat(onset=onset, role=_role(BREATH_ROLE_CARRY), prev_pos=None)


def check_a_shadow_seat_out_of_compass_is_refused() -> None:
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, bounds=_W, runner_notes=_C5,
                        compass=(55, 89))
    onset = shadow_breath_onset(window=w, j=0, onsets=(_F(3, 2),), role=_role(BREATH_ROLE_LAND))
    with pytest.raises(AssertionError, match="outside its compass"):
        shadow_seat(onset=onset, role=_role(BREATH_ROLE_LAND), prev_pos=None)
