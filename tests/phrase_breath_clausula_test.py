"""planner.phrase_breath_clausula: the approach BUILT TOWARD its landing (the BR design's S4.2 rule 5), on the plain
tonic bar of tests/breath_runner_fixture.py (C major; the soprano's planned seat C5, its third E5).

- the upper member by STEP ADJACENCY among the planned seat's anchors: a last note a step from the third lands on
  the third, a step from the root only on the root, else the third with the last note made its step neighbour on the
  side the walk arrives from (a repeat of the landing: the side its previous note came from);
- L025: the landing is the planned seat's anchor -- must reject a member or an octave chosen by proximity (a last
  note a step from the third an octave UP still lands on the planned seat's third, its clausula below it);
- the lower part: a last note on its landing pitch becomes its step neighbour; any other interval stands;
- no repeat into the clausula: a repeated note is merged while the merged note stays under a felt beat, else the
  previous note takes the landing's other step neighbour (the encircling clausula) -- must reject a merged clausula of
  a felt beat (revision 2's `prelude_drawn_2` b15 shape) and a clausula repeating its previous note;
- a clausula off the approach window's key is refused (L030), never left unbuilt.
"""
from fractions import Fraction

import pytest

from common.constants_breath import BREATH_MEMBER_ROOT, BREATH_MEMBER_THIRD
from planner.phrase_breath_clausula import land_upper, lower_clausula, no_repeat, put_last
from planner.phrase_breath_seat import anchor
from planner.spun_runner_geometry import RunnerWindow
from tests import breath_runner_fixture as fx

_Q = Fraction(1, 8)


def _w(lead: int = fx.SOPRANO) -> RunnerWindow:
    return fx.windows(kind=fx.PLAIN, lead=lead)[lead][1]


def _midi(rw: RunnerWindow, pos: int) -> int:
    return rw.frame.pos_midi(pos)


def check_a_last_note_a_step_from_the_third_lands_on_the_third() -> None:
    rw = _w()
    third, root = anchor(rw, 0, BREATH_MEMBER_THIRD), anchor(rw, 0, BREATH_MEMBER_ROOT)
    assert land_upper(rw=rw, shift=0, last_midi=_midi(rw, third + 1), prev_midi=None, settle=False) == (
        BREATH_MEMBER_THIRD, third, None)
    assert land_upper(rw=rw, shift=0, last_midi=_midi(rw, root + 1), prev_midi=None, settle=False) == (
        BREATH_MEMBER_THIRD, third, None), "the second steps to both: the third first"
    assert land_upper(rw=rw, shift=0, last_midi=_midi(rw, root - 1), prev_midi=None, settle=False) == (
        BREATH_MEMBER_ROOT, root, None)


def check_the_thinning_commas_settle_lands_on_the_third_never_the_root() -> None:
    """Must-reject (S4.2): at the thinning comma's settle a last note a step from the ROOT alone does not land the upper
    part on the root while the seat keeps a third -- it lands on the third, the last note made its step neighbour."""
    rw = _w()
    third, root = anchor(rw, 0, BREATH_MEMBER_THIRD), anchor(rw, 0, BREATH_MEMBER_ROOT)
    assert land_upper(rw=rw, shift=0, last_midi=_midi(rw, root - 1), prev_midi=None, settle=True) == (
        BREATH_MEMBER_THIRD, third, third - 1)
    assert land_upper(rw=rw, shift=0, last_midi=_midi(rw, third + 1), prev_midi=None, settle=True) == (
        BREATH_MEMBER_THIRD, third, None)


def check_otherwise_the_last_note_becomes_the_thirds_step_neighbour_on_its_side() -> None:
    rw = _w()
    third = anchor(rw, 0, BREATH_MEMBER_THIRD)
    assert land_upper(rw=rw, shift=0, last_midi=_midi(rw, third + 2), prev_midi=None, settle=False)[2] == third + 1
    assert land_upper(rw=rw, shift=0, last_midi=_midi(rw, third - 4), prev_midi=None, settle=False)[2] == third - 1
    on = _midi(rw, third)
    upper = {"settle": False, "rw": rw, "shift": 0, "last_midi": on}
    assert land_upper(prev_midi=on + 3, **upper)[2] == third + 1, "a repeat from above"
    assert land_upper(prev_midi=on - 3, **upper)[2] == third - 1, "a repeat from below"
    assert land_upper(prev_midi=None, **upper)[2] == third - 1, "a lone repeat: below"


def check_the_landing_is_the_planned_seats_anchor_never_an_octave_by_proximity() -> None:
    """Must-reject (L025): a last note a step above the third an OCTAVE up does not move the landing up an octave;
    the landing stays the planned seat's third and the clausula is made its step neighbour from above."""
    rw = _w()
    third = anchor(rw, 0, BREATH_MEMBER_THIRD)
    member, land, last = land_upper(rw=rw, shift=0, last_midi=_midi(rw, third + 8), prev_midi=None,
                                    settle=False)
    assert (member, land, last) == (BREATH_MEMBER_THIRD, third, third + 1)


def check_the_lower_part_steps_off_its_landing_pitch_only() -> None:
    rw = _w(lead=fx.BASS)
    root = anchor(rw, 0, BREATH_MEMBER_ROOT)
    above = [(Fraction(1), _Q, root + 1), (Fraction(9, 8), _Q, root)]
    below = [(Fraction(1), _Q, root - 2), (Fraction(9, 8), _Q, root)]
    leap = [(Fraction(1), _Q, root + 2), (Fraction(9, 8), _Q, root + 4)]
    assert lower_clausula(above, rw_from=rw, rw_to=rw, land=root, felt=fx.FELT) == [
        (Fraction(1), _Q, root - 1), (Fraction(9, 8), _Q, root + 1)], (
        "from above: the upper neighbour, and the encircling note breaks the repeat it makes")
    assert lower_clausula(below, rw_from=rw, rw_to=rw, land=root, felt=fx.FELT)[-1][2] == root - 1
    assert lower_clausula(leap, rw_from=rw, rw_to=rw, land=root, felt=fx.FELT) == leap, "a leap into the root stands"


def check_a_repeat_is_merged_under_a_felt_beat() -> None:
    rw = _w()
    third = anchor(rw, 0, BREATH_MEMBER_THIRD)
    walk = [(Fraction(1), _Q, third - 2), (Fraction(9, 8), Fraction(1, 16), third + 1),
            (Fraction(19, 16), Fraction(1, 16), third + 1)]
    assert no_repeat(walk, rw_from=rw, rw_to=rw, pos=third + 1, landing=third, felt=fx.FELT) == [
        walk[0], (Fraction(9, 8), _Q, third + 1)]


def check_a_merged_clausula_of_a_felt_beat_is_refused_for_the_encircling_note() -> None:
    """Must-reject the merged note of a felt beat (here exactly one: two quavers): the previous note takes the
    landing's other step neighbour, so the clausula repeats nothing."""
    rw = _w()
    third = anchor(rw, 0, BREATH_MEMBER_THIRD)
    walk = [(Fraction(1), _Q, third + 1), (Fraction(9, 8), _Q, third + 1)]
    got = no_repeat(walk, rw_from=rw, rw_to=rw, pos=third + 1, landing=third, felt=fx.FELT)
    assert got == [(Fraction(1), _Q, third - 1), (Fraction(9, 8), _Q, third + 1)]
    assert got[-2][2] != got[-1][2] and max(d for _o, d, _p in got) < fx.FELT


def check_put_last_restates_the_clausula_and_applies_the_no_repeat_rule() -> None:
    rw = _w()
    third = anchor(rw, 0, BREATH_MEMBER_THIRD)
    walk = [(Fraction(1), _Q, third + 1), (Fraction(9, 8), _Q, third + 3)]
    got = put_last(walk, rw_from=rw, rw_to=rw, pos=third + 1, landing=third, felt=fx.FELT)
    assert got == [(Fraction(1), _Q, third - 1), (Fraction(9, 8), _Q, third + 1)]
    assert put_last(walk, rw_from=rw, rw_to=rw, pos=third - 1, landing=None, felt=fx.FELT)[-1][2] == third - 1


def check_an_encircling_note_off_the_approach_windows_key_is_refused() -> None:
    """Must-reject: the repeated D5 into the C-major third would encircle from F5, off a G-major frame's naturals --
    refused, never left as a held note of a felt beat."""
    rw_c, rw_g = _w(), fx.windows(kind=fx.COMMA, lead=fx.SOPRANO, key="G")[fx.SOPRANO][2]
    third = anchor(rw_c, 0, BREATH_MEMBER_THIRD)
    d5 = next(p for p in range(rw_g.base - 14, rw_g.base + 15) if rw_g.frame.pos_midi(p) == _midi(rw_c, third - 1))
    walk = [(Fraction(1), _Q, d5), (Fraction(9, 8), _Q, d5)]
    with pytest.raises(AssertionError, match="the encircling note"):
        no_repeat(walk, rw_from=rw_g, rw_to=rw_c, pos=third - 1, landing=third, felt=fx.FELT)


def check_a_clausula_off_the_approach_windows_key_is_refused() -> None:
    """Must-reject: the C-major landing's F (the third's upper step) is off a G-major frame's naturals."""
    rw_c, rw_g = _w(), fx.windows(kind=fx.COMMA, lead=fx.SOPRANO, key="G")[fx.SOPRANO][2]
    third = anchor(rw_c, 0, BREATH_MEMBER_THIRD)
    walk = [(Fraction(1), _Q, rw_g.base), (Fraction(9, 8), _Q, rw_g.base + 1)]
    with pytest.raises(AssertionError, match="off the approach window's key"):
        put_last(walk, rw_from=rw_g, rw_to=rw_c, pos=third + 1, landing=third, felt=fx.FELT)
