"""realizer.spun_breath_segments: the principal's part of a phrase breath, per tier, side and CALLING family (the BR
design's S5.1), its carried rhythm's onsets, and the carry switch (critique 2 music MAJOR 1).

- a comma's lower principal holds into the landing (the thinning comma's arrival) and lands there; its upper
  principal carries into the leading tone and lands by step (at a thinning comma: the resolution at the arrival, then
  the continuation into its own landing);
- plain: a residual's principal carries the approach; a held family lands on its own strike from W's start (stepping
  in as the upper part); a moving upper family keeps its onsets and steps into its landing; the shadow and a lower family keep their onsets;
- the family decides the segments, so a window's roles read the CALLING family: must reject reading the landing
  span's (a held family's strike landing for a moving peer's window);
- the carry switch fires exactly where the step note falls on a felt beat and lasts a felt beat or more (equality
  fires); must reject a non-positive carried rhythm.
"""
from fractions import Fraction

import pytest

from common.constants_breath import (
    BREATH_LAST_LEADING_TONE,
    BREATH_LAST_STEP,
    BREATH_ROLE_CARRY,
    BREATH_ROLE_HOLD,
    BREATH_ROLE_LAND,
    BREATH_SEGMENT_BASE,
    BREATH_SEGMENT_BASE_STEP,
    BREATH_SEGMENT_STRIKE_LAND,
)
from common.constants_figuration import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    FIGURE_FAMILY_SUSPENSION,
)
from realizer.spun_breath_segments import Segment, carries, on_felt_beat, onsets_from, segments
from tests.breath_window_fixture import COMMA, HOLDS, LANDS_AT_P, PLAIN, THINNING, a_touch

_P, _A, _T, _REL = Fraction(1), Fraction(5, 4), Fraction(3, 2), Fraction(15, 8)
_FELT = Fraction(1, 4)


def _kinds(segs: tuple[Segment, ...]) -> list[tuple[Fraction, Fraction, str]]:
    return [(s.start, s.end, s.kind) for s in segs]


def check_a_commas_lower_principal_holds_into_the_landing_and_lands_there() -> None:
    full = segments(touch=a_touch(kind=COMMA), runner_above=True, family=FIGURE_FAMILY_DIALOGUE)
    thin = segments(touch=a_touch(kind=THINNING), runner_above=True, family=FIGURE_FAMILY_GESTURE)
    assert _kinds(full) == [(_P, _T, BREATH_ROLE_HOLD), (_T, _REL, BREATH_ROLE_LAND)]
    assert _kinds(thin) == [(_P, _A, BREATH_ROLE_HOLD), (_A, _REL, BREATH_ROLE_LAND)]
    assert not any(s.step_in for s in full + thin)


def check_a_commas_upper_principal_carries_into_the_leading_tone_and_steps_into_the_tonic() -> None:
    full = segments(touch=a_touch(kind=COMMA, mode=HOLDS), runner_above=False, family=FIGURE_FAMILY_DIALOGUE)
    assert _kinds(full) == [(_P, _T, BREATH_ROLE_CARRY), (_T, _REL, BREATH_ROLE_LAND)]
    assert full[0].last == BREATH_LAST_LEADING_TONE and full[0].avoid_root and full[1].step_in


def check_a_thinning_commas_upper_principal_resolves_at_the_arrival_and_settles_a_felt_beat_later() -> None:
    thin = segments(touch=a_touch(kind=THINNING, mode=HOLDS), runner_above=False, family=FIGURE_FAMILY_DIALOGUE)
    assert _kinds(thin) == [(_P, _A, BREATH_ROLE_CARRY), (_A, _T, BREATH_ROLE_CARRY), (_T, _REL, BREATH_ROLE_LAND)]
    assert thin[0].last == BREATH_LAST_LEADING_TONE and not thin[0].opens_on_tonic
    assert thin[1].opens_on_tonic and thin[1].last == BREATH_LAST_STEP and thin[1].avoid_root and thin[2].step_in


@pytest.mark.parametrize("runner_above, last, step_in", [(True, None, False), (False, BREATH_LAST_STEP, True)])
def check_a_residuals_principal_carries_the_approach(runner_above: bool, last: str | None, step_in: bool) -> None:
    got = segments(touch=a_touch(kind=PLAIN, mode=LANDS_AT_P), runner_above=runner_above,
                   family=FIGURE_FAMILY_DIALOGUE)
    assert _kinds(got) == [(_P, _T, BREATH_ROLE_CARRY), (_T, _REL, BREATH_ROLE_LAND)]
    assert got[0].last == last and got[1].step_in == step_in


@pytest.mark.parametrize("family", [FIGURE_FAMILY_GESTURE, FIGURE_FAMILY_SUSPENSION])
@pytest.mark.parametrize("runner_above", [True, False])
def check_a_held_family_lands_on_its_own_strike_from_ws_start(family: str, runner_above: bool) -> None:
    """As the upper part (the runner below) it steps into that strike (`step_in`: built to the step its assert
    checks, S7.2); as the lower part it does not."""
    got = segments(touch=a_touch(kind=PLAIN), runner_above=runner_above, family=family)
    assert _kinds(got) == [(Fraction(1), _REL, BREATH_SEGMENT_STRIKE_LAND)] and got[0].step_in == (not runner_above)


def check_a_moving_upper_family_steps_into_its_landing_and_the_rest_keep_their_onsets() -> None:
    peer = segments(touch=a_touch(kind=PLAIN), runner_above=False, family=FIGURE_FAMILY_DIALOGUE)
    shadow = segments(touch=a_touch(kind=PLAIN), runner_above=False, family=FIGURE_FAMILY_PARALLEL)
    leap = segments(touch=a_touch(kind=PLAIN), runner_above=True, family=FIGURE_FAMILY_LEAPBASS)
    assert _kinds(peer) == [(_P, _T, BREATH_SEGMENT_BASE_STEP), (_T, _REL, BREATH_ROLE_LAND)]
    assert peer[0].last == BREATH_LAST_STEP and peer[1].step_in
    assert _kinds(shadow) == _kinds(leap) == [(_P, _T, BREATH_SEGMENT_BASE), (_T, _REL, BREATH_ROLE_LAND)]
    assert not shadow[1].step_in and not leap[1].step_in


def check_the_segments_read_the_calling_family_never_the_landing_spans() -> None:
    """Must reject: a moving peer's window read as the landing span's held family would strike-land it."""
    peer = segments(touch=a_touch(kind=PLAIN), runner_above=True, family=FIGURE_FAMILY_DIALOGUE)
    held = segments(touch=a_touch(kind=PLAIN), runner_above=True, family=FIGURE_FAMILY_GESTURE)
    assert peer != held and BREATH_SEGMENT_STRIKE_LAND not in [s.kind for s in peer]


def check_a_carried_rhythm_tiles_from_its_start() -> None:
    assert onsets_from(start=_P, end=_T, rhythm=(Fraction(1, 8),)) == [_P, Fraction(9, 8), _A, Fraction(11, 8)]
    assert onsets_from(start=_P, end=_T, rhythm=(Fraction(1, 8), Fraction(1, 4))) == [_P, Fraction(9, 8),
                                                                                      Fraction(11, 8)]
    assert onsets_from(start=_T, end=_T, rhythm=(Fraction(1, 8),)) == []


@pytest.mark.parametrize("rhythm", [(), (Fraction(0),), (Fraction(1, 8), Fraction(-1, 8))])
def check_a_carried_rhythm_must_be_positive(rhythm: tuple[Fraction, ...]) -> None:
    with pytest.raises(AssertionError, match="must be positive IOIs"):
        onsets_from(start=_P, end=_T, rhythm=rhythm)


def check_the_carry_switch_fires_on_a_felt_beat_step_of_a_felt_beat_or_more() -> None:
    """The step note at 5/4 lasts to 3/2 (exactly a felt beat): it carries; at 11/8 (an eighth, off the beat), or with
    no own onset, it does not; on the beat but shorter than a felt beat it does not."""
    assert carries(own=[_P, _A], end=_T, felt=_FELT, bar_start=_P)
    assert not carries(own=[_P, Fraction(11, 8)], end=_T, felt=_FELT, bar_start=_P)
    assert not carries(own=[], end=_T, felt=_FELT, bar_start=_P)
    assert not carries(own=[_P, _A], end=Fraction(11, 8), felt=_FELT, bar_start=_P)
    assert on_felt_beat(onset=Fraction(7, 4), felt=_FELT, bar_start=_P)
    assert not on_felt_beat(onset=Fraction(7, 4), felt=Fraction(1, 2), bar_start=_P)
