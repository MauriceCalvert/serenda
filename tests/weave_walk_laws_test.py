"""The walking bass's LAWS (design_fortspinnung.md S8.13.3, S8.13.10-S8.13.12): the contour laws (N1, N2, N4, the
circle), the goes-somewhere laws (GS1-GS4), N3, and the line against the fixed upper parts -- consonance on the beat,
the treated-dissonance exemption (an upper NON-chord tone carries its own dissonance), off-beat arpeggiation (a bass
chord tone is free off the beat), passing treatment, no crossing, no parallel perfects. Every law ships fixtures it
must reject."""
from dataclasses import replace
from fractions import Fraction

from tests.weave_walk_fixture import note, walk_frame, walk_plan
from weave.weave_walk_against import against_uppers
from weave.weave_walk_contour import aba_ok, circles, shape, spelled_ok, step_turns
from weave.weave_walk_laws import bar_has_leap
from weave.weave_walk_seat import BassNote
from weave.weave_walk_somewhere import goes_somewhere, held_chord_ok, octaves_ok

F = Fraction
Q = F(1, 8)
EP = F(2)          # the fixture episode's first half bar: i (A C E); [5/2, 3) VI; [3, 7/2) iv; [7/2, 4) V


def _bass(*pitches: int, at: Fraction = EP) -> list:
    return [note(2, p, at + i * Q, Q) for i, p in enumerate(pitches)]


def _walk(*pairs: tuple[int, int], at: Fraction = EP) -> list[BassNote]:
    return [BassNote(pos, pitch, at + i * Q, Q) for i, (pos, pitch) in enumerate(pairs)]


# --- N4 and the leap law ---------------------------------------------------------------------------------------------

def check_spelled_intervals_are_steps_and_consonant_leaps() -> None:
    for steps, semis in ((1, 1), (1, 2), (-2, 3), (2, 4), (3, 5), (4, 7), (-5, 8), (5, 9), (7, 12)):
        assert spelled_ok(steps, semis), (steps, semis)


def check_spelled_refuses_repeats_augmented_and_diminished_leaps_and_sevenths() -> None:
    for steps, semis in ((0, 0), (1, 3), (3, 6), (4, 6), (6, 10), (6, 11), (2, 2)):
        assert not spelled_ok(steps, semis), (steps, semis)


# --- the circle, N1, N2 ----------------------------------------------------------------------------------------------

def check_a_circle_is_a_return_within_five_quavers_and_a_third() -> None:
    assert circles([64, 62, 60, 64]) == [3]                  # Bob's E D C E
    assert circles([64, 62, 60, 57]) == []                   # goes somewhere
    assert circles([64, 71, 64]) == []                       # an octave-ish excursion is no circle
    assert circles([64, 62, 60, 59, 57, 64]) == []           # past five quavers


def check_n1_finds_a_turn_between_two_steps_only() -> None:
    assert step_turns([0, 1, 0]) == [1]
    assert step_turns([0, 1, 2, 3]) == []
    assert step_turns([0, 3, 0]) == []


def check_n2_refuses_aba_b_and_a_step_neighbour_not_left_by_a_leap() -> None:
    assert not aba_ok([0, 1, 0, 1])
    assert not aba_ok([0, 1, 0, -1])
    assert aba_ok([0, 1, 0, -3])                              # a neighbour left by a fourth
    assert aba_ok([0, 2, 0, 1])                               # a third is no step neighbour


def check_shape_names_the_interval_family() -> None:
    assert shape([0, 1, 3, 7]) == "stl"


# --- GS1-GS4 and N3 --------------------------------------------------------------------------------------------------

def check_gs1_refuses_a_pitch_recurring_within_a_half_bar_and_its_arrival() -> None:
    fr = walk_frame()
    line = _walk((7, 45), (9, 48), (11, 52), (14, 57), (7, 45))
    assert not goes_somewhere(fr, {0: [45, 48, 52, 57], 1: [45]}, [0, 1], line)
    assert goes_somewhere(fr, {0: [45, 48, 52, 57], 1: [53]}, [0, 1], line[:4] + _walk((10, 53), at=EP + F(1, 2)))


def check_gs2_refuses_a_bar_seat_that_does_not_move_or_returns_an_octave() -> None:
    fr = walk_frame()
    still = _walk((7, 45)) + _walk((8, 47), at=F(3))           # A2 then B2: a step, under a minor third
    octave = _walk((7, 45)) + _walk((14, 57), at=F(3))         # A2 then A3: an octave return
    moving = _walk((7, 45)) + _walk((10, 50), at=F(3))         # A2 then D3: a fourth
    assert not goes_somewhere(fr, {0: [45], 2: [47]}, [0, 2], still)
    assert not goes_somewhere(fr, {0: [45], 2: [57]}, [0, 2], octave)
    assert goes_somewhere(fr, {0: [45], 2: [50]}, [0, 2], moving)


def check_gs3_refuses_a_turn_where_the_plan_holds_a_chord() -> None:
    fr = walk_frame(plan=walk_plan(progression=(1, 1, 4, 5)))     # i held over bar 3
    turning = _walk((7, 45), (9, 48), (11, 52), (9, 48), (7, 45))
    rising = _walk((7, 45), (9, 48), (11, 52), (12, 53), (14, 57))
    assert not held_chord_ok(fr, turning)
    assert held_chord_ok(fr, rising)
    assert held_chord_ok(replace(fr, slots=walk_frame().slots), turning)


def check_gs4_refuses_two_octave_leaps_in_a_bar() -> None:
    fr = walk_frame()
    two = _walk((7, 45), (14, 57), (13, 55), (6, 43), (8, 47))   # A2-A3, then G3-G2: two octaves in bar 3
    one = _walk((7, 45), (14, 57), (13, 55), (12, 53), (11, 52))
    assert not octaves_ok(fr, two)
    assert octaves_ok(fr, one)


def check_n3_wants_a_leap_of_a_fourth_in_each_full_bar() -> None:
    fr = walk_frame()
    steps = _walk((7, 45), (8, 47), (9, 48), (10, 50), (11, 52), (12, 53), (13, 55), (14, 57), (15, 59))
    leap = _walk((7, 45), (10, 50), (9, 48), (8, 47))
    assert not bar_has_leap(fr, steps, 0)
    assert bar_has_leap(fr, leap, 0)


# --- against the fixed upper parts -----------------------------------------------------------------------------------

def check_the_bass_never_crosses_or_meets_an_upper_part() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 2)), note(1, 69, EP, F(1, 2))]
    assert not against_uppers(fr, _bass(69), uppers)
    assert against_uppers(fr, _bass(45), uppers)


def check_an_on_beat_bass_dissonant_with_an_upper_chord_tone_is_refused() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 4)), note(1, 69, EP, F(1, 4))]     # E5 and A4: chord tones of i
    assert not against_uppers(fr, _bass(50), uppers)                   # D3: a ninth under E5
    assert not against_uppers(fr, _bass(52), uppers)                   # E3: a fourth under A4 -- a 6/4 on the beat


def check_an_upper_non_chord_tone_carries_its_own_dissonance() -> None:
    fr = walk_frame()
    uppers = [note(0, 74, EP, F(1, 4)), note(1, 64, EP, F(1, 4))]     # D5 (no tone of i) over E4
    assert against_uppers(fr, _bass(45), uppers)                       # A2 under D5: the suspension's own fourth


def check_an_off_beat_bass_chord_tone_arpeggiates_freely() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 4)), note(1, 69, EP, F(1, 4))]
    assert against_uppers(fr, _bass(45, 52), uppers)                   # E3 off the beat: a fourth under A4, a chord tone


def check_an_off_beat_bass_non_chord_tone_must_pass_by_step() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 4)), note(1, 69, EP, F(1, 4))]
    assert not against_uppers(fr, _bass(57, 47, 45), uppers)           # B2 entered by a seventh: a fourth under E5
    assert against_uppers(fr, _bass(45, 47, 48), uppers)               # B2 passing A2 -> C3


def check_parallel_perfects_with_an_upper_part_are_refused() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, Q), note(0, 77, EP + Q, Q), note(1, 64, EP, Q), note(1, 65, EP + Q, Q)]
    assert not against_uppers(fr, _bass(45, 46), uppers)               # A2-Bb2 under E4-F4: fifths
    assert against_uppers(fr, _bass(45, 50), uppers)
