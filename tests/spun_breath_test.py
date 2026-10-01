"""realizer.spun_breath: the role table of a phrase breath in one principal window (the BR design's S5, S5.1, S5.3).

- no breath: the family's own onsets, no role;
- a comma's lower principal: the hold struck at P in the approach window, sounding to the landing; the landing in W,
  to the release; the family's onsets over P dropped;
- a thinning comma's upper principal: the approach rhythm tiled from P, its last the leading tone, the one before it
  the leading tone's approach, the resolution at the arrival, the continuation, the landing -- the roles placed
  per segment across the two windows, each a fixed point for L but the carry's middle notes;
- a held family lands on its own last strike at or before the landing (W's start where it has none), its later
  strikes dropped;
- a moving upper family: its own onsets with the last a carried step -- or, where that step would be a felt beat on a
  felt beat, the approach rhythm carried, its on-beat notes but the last chord tones;
- the CALLING family decides (must reject reading the landing span's family);
- `breath_onset`: a hold or landing sounds to its end, strong, stating the root below, the approach lean void.
"""
from fractions import Fraction

from common.constants_breath import BREATH_ROLE_CARRY, BREATH_ROLE_HOLD, BREATH_ROLE_LAND
from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_LEAPBASS
from realizer.spun_breath import BreathRole, breath_onset, role_table
from realizer.spun_request import SpunWindow
from realizer.spun_vertical import spun_onset
from tests.breath_window_fixture import C3, C5, COMMA, G3, HOLDS, PLAIN, THINNING, a_breath_window, a_touch

_F = Fraction
_REL = _F(15, 8)
_RUNNER = ((_F(1), _F(1, 8), 76, 3),)


def _kinds(window: SpunWindow, base: list[Fraction], family: str) -> list[tuple[Fraction, str | None]]:
    table = role_table(window=window, base=base, family=family)
    return [(o, None if o not in table.roles else table.roles[o].kind) for o in table.onsets]


def check_no_breath_keeps_the_familys_own_onsets() -> None:
    window = a_breath_window(touch=None, runner_above=True, base_pos=C3)
    table = role_table(window=window, base=[_F(1), _F(3, 2)], family=FIGURE_FAMILY_DIALOGUE)
    assert table.onsets == (_F(1), _F(3, 2)) and not table.roles


def check_a_commas_lower_principal_holds_from_p_and_lands_in_w() -> None:
    touch = a_touch(kind=COMMA)
    v = a_breath_window(touch=touch, runner_above=True, base_pos=G3, bounds=(_F(1), _F(3, 2)))
    w = a_breath_window(touch=touch, runner_above=True, base_pos=C3, bounds=(_F(3, 2), _F(2)))
    held = role_table(window=v, base=[_F(1), _F(5, 4)], family=FIGURE_FAMILY_DIALOGUE)
    lands = role_table(window=w, base=[_F(3, 2), _F(7, 4)], family=FIGURE_FAMILY_DIALOGUE)
    assert held.onsets == (_F(1),) and held.roles[_F(1)].kind == BREATH_ROLE_HOLD and held.roles[_F(1)].end == _F(3, 2)
    assert lands.onsets == (_F(3, 2),) and lands.roles[_F(3, 2)].kind == BREATH_ROLE_LAND
    assert lands.roles[_F(3, 2)].end == _REL


def check_a_thinning_commas_upper_principal_carries_resolves_and_lands() -> None:
    touch = a_touch(kind=THINNING, mode=HOLDS, rhythm=(_F(1, 16),))
    v = a_breath_window(touch=touch, runner_above=False, base_pos=G3 + 14, bounds=(_F(1), _F(5, 4)))
    w = a_breath_window(touch=touch, runner_above=False, base_pos=C5, bounds=(_F(5, 4), _F(2)))
    into = role_table(window=v, base=[_F(1)], family=FIGURE_FAMILY_DIALOGUE)
    after = role_table(window=w, base=[_F(5, 4)], family=FIGURE_FAMILY_DIALOGUE)
    assert into.onsets == (_F(1), _F(17, 16), _F(9, 8), _F(19, 16))
    assert after.onsets == (_F(5, 4), _F(21, 16), _F(11, 8), _F(23, 16), _F(3, 2))
    lt, before_lt, middle = into.roles[_F(19, 16)], into.roles[_F(9, 8)], into.roles[_F(17, 16)]
    assert lt.last and lt.reaches_leading_tone and lt.end == _F(5, 4) and before_lt.penult and not middle.penult
    resolution, step, land = after.roles[_F(5, 4)], after.roles[_F(23, 16)], after.roles[_F(3, 2)]
    assert resolution.first and resolution.segment.opens_on_tonic and step.last and land.kind == BREATH_ROLE_LAND
    assert [into.roles[o].fixed for o in into.onsets] == [False, False, True, True]
    assert all(r.fixed for r in (resolution, step, land)) and not after.roles[_F(21, 16)].fixed


def check_a_held_family_lands_on_its_own_last_strike_at_or_before_the_landing() -> None:
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3)
    got = _kinds(w, [_F(1), _F(5, 4), _F(3, 2), _F(7, 4)], FIGURE_FAMILY_GESTURE)
    assert got == [(_F(1), None), (_F(5, 4), None), (_F(3, 2), BREATH_ROLE_LAND)]
    assert role_table(window=w, base=[_F(1), _F(5, 4)], family=FIGURE_FAMILY_GESTURE).roles[_F(5, 4)].end == _REL


def check_a_held_family_with_no_strike_by_the_landing_strikes_at_ws_start() -> None:
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3)
    assert _kinds(w, [_F(7, 4)], FIGURE_FAMILY_GESTURE) == [(_F(1), BREATH_ROLE_LAND)]


def check_a_moving_upper_family_steps_into_its_landing() -> None:
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5)
    got = role_table(window=w, base=[_F(1), _F(9, 8), _F(11, 8), _F(13, 8)], family=FIGURE_FAMILY_DIALOGUE)
    assert [(o, got.roles.get(o) and got.roles[o].kind) for o in got.onsets] == [
        (_F(1), None), (_F(9, 8), None), (_F(11, 8), BREATH_ROLE_CARRY), (_F(3, 2), BREATH_ROLE_LAND)]
    assert got.roles[_F(11, 8)].last and got.roles[_F(11, 8)].fixed and got.roles[_F(11, 8)].end == _F(3, 2)


def check_a_step_note_of_a_felt_beat_on_the_beat_carries_the_approach_rhythm() -> None:
    """Its own step note at 5/4 would last a crotchet: the approach quavers are carried instead, the on-beat notes (1,
    5/4) chord tones, the last (11/8) the step."""
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=False, base_pos=C5)
    got = role_table(window=w, base=[_F(1), _F(5, 4)], family=FIGURE_FAMILY_DIALOGUE)
    assert got.onsets == (_F(1), _F(9, 8), _F(5, 4), _F(11, 8), _F(3, 2))
    assert [got.roles[o].chord for o in got.onsets[:4]] == [True, False, True, False]
    assert all(got.roles[o].kind == BREATH_ROLE_CARRY for o in got.onsets[:4]) and got.roles[_F(11, 8)].fixed


def check_the_roles_read_the_calling_family() -> None:
    """The moving bass strikes on through P and lands at the landing; must reject reading its window as the landing
    span's held family, which would land it on its own strike at 11/8 instead."""
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3)
    base = [_F(1), _F(11, 8), _F(7, 4)]
    assert _kinds(w, base, FIGURE_FAMILY_LEAPBASS) == [(_F(1), None), (_F(11, 8), None), (_F(3, 2), BREATH_ROLE_LAND)]
    assert _kinds(w, base, FIGURE_FAMILY_GESTURE) == [(_F(1), None), (_F(11, 8), BREATH_ROLE_LAND)]


def check_a_role_onset_sounds_to_its_end_strong_and_stating_the_root_below() -> None:
    w = a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, runner_notes=_RUNNER)
    onsets = (_F(1), _F(3, 2))
    own = spun_onset(window=w, j=1, onsets=onsets, end=_F(2))
    land = role_table(window=w, base=list(onsets), family=FIGURE_FAMILY_DIALOGUE).roles[_F(3, 2)]
    got = breath_onset(onset=own, role=land)
    assert (got.end, got.strong, got.states_root, got.approach) == (_REL, True, True, None)
    carry = BreathRole(kind=BREATH_ROLE_CARRY, segment=land.segment, end=_F(7, 4), first=True, last=False, penult=False,
                       chord=False)
    assert breath_onset(onset=own, role=carry).end == _F(7, 4) and breath_onset(onset=own, role=None) is own
