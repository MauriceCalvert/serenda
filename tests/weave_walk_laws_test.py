"""The walking bass's LAWS (design_fortspinnung.md S8.13.3, S8.13.10-S8.13.12, his rulings S8.13.17-S8.13.18): N4
HARD; N1, N2, the circle, GS1-GS4 and R6 PREFERENCES, counted; N3 DELETED; against the fixed upper parts the HARD
treatment -- consonance on the beat read from the lower note, the treated-dissonance exemption (an upper NON-chord tone
carries its own dissonance; in the landing bar not when leapt into and left upward, or left by leap: S8.13.19),
off-beat arpeggiation, passing treatment -- and the COSTS: crossing and parallels
(estimated for the order, read by the checker), Bob's doubled leading tone. Every law ships fixtures it must reject."""
from dataclasses import replace
from fractions import Fraction

from tests.weave_walk_fixture import note, walk_frame, walk_plan
from weave.weave_walk_against import crossings, doubled_leading, treated_ok
from weave.weave_walk_contour import aba_breaches, circles, shape, spelled_ok, step_turns
from weave.weave_walk_laws import estimate, hard_ok
from weave.weave_walk_prefs import breaches
from weave.weave_walk_seat import BassNote
from weave.weave_walk_somewhere import gs1_r6, gs2, gs3, gs4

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


def check_n2_counts_aba_b_and_a_step_neighbour_not_left_by_a_leap() -> None:
    assert aba_breaches([0, 1, 0, 1]) > 0
    assert aba_breaches([0, 1, 0, -1]) > 0
    assert aba_breaches([0, 1, 0, -3]) == 0                   # a neighbour left by a fourth
    assert aba_breaches([0, 2, 0, 1]) == 0                    # a third is no step neighbour


def check_shape_names_the_interval_family() -> None:
    assert shape([0, 1, 3, 7]) == "stl"


# --- GS1-GS4, R6: preferences, counted (S8.13.17) --------------------------------------------------------------------

def check_gs1_counts_a_pitch_recurring_within_a_half_bar_and_its_arrival() -> None:
    fr = walk_frame()
    line = _walk((7, 45), (9, 48), (11, 52), (14, 57))
    assert gs1_r6(fr, line + _walk((7, 45), at=EP + F(1, 2))) == 1
    assert gs1_r6(fr, line + _walk((10, 53), at=EP + F(1, 2))) == 0


def check_gs2_counts_a_bar_seat_that_does_not_move_or_returns_an_octave() -> None:
    fr = walk_frame()
    assert gs2(fr, _walk((7, 45)) + _walk((8, 47), at=F(3))) == 1          # A2 then B2: a step, under a minor third
    assert gs2(fr, _walk((7, 45)) + _walk((14, 57), at=F(3))) == 1         # A2 then A3: an octave return
    assert gs2(fr, _walk((7, 45)) + _walk((10, 50), at=F(3))) == 0         # A2 then D3: a fourth


def check_gs3_counts_a_turn_where_the_plan_holds_a_chord() -> None:
    fr = walk_frame(plan=walk_plan(progression=(1, 1, 4, 5)))     # i held over bar 3
    turning = _walk((7, 45), (9, 48), (11, 52), (9, 48), (7, 45))
    rising = _walk((7, 45), (9, 48), (11, 52), (12, 53), (14, 57))
    assert gs3(fr, turning) == 1
    assert gs3(fr, rising) == 0
    assert gs3(replace(fr, slots=walk_frame().slots), turning) == 0


def check_gs4_counts_two_octave_leaps_in_a_bar() -> None:
    fr = walk_frame()
    two = _walk((7, 45), (14, 57), (13, 55), (6, 43), (8, 47))   # A2-A3, then G3-G2: two octaves in bar 3
    one = _walk((7, 45), (14, 57), (13, 55), (12, 53), (11, 52))
    assert gs4(fr, two) > 0
    assert gs4(fr, one) == 0


def check_n3_is_deleted_a_stepwise_bar_breaches_nothing() -> None:
    """His ruling (S8.13.17): N3 suppressed the scale-wise walking Bob praised."""
    fr = walk_frame()
    steps = _walk((7, 45), (8, 47), (9, 48), (10, 50), (11, 52), (12, 53), (13, 55), (14, 57), (15, 59))
    assert breaches(fr, steps) == 0
    assert breaches(fr, _walk((7, 45), (8, 47), (7, 45), (8, 47))) > 0     # an a-b-a-b still counts


# --- against the fixed upper parts: the HARD treatment, the costs ----------------------------------------------------

def check_crossing_is_a_cost_never_a_refusal() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 2)), note(1, 64, EP, F(1, 2))]     # E5 and E4: chord tones of i
    assert treated_ok(fr, _bass(72), uppers)                           # C5 above E4: a sixth over the true bass E4
    assert not treated_ok(fr, _bass(69), uppers)                       # A4 above E4: a fourth over it, on the beat
    assert crossings(_bass(72), uppers) == 1
    assert crossings(_bass(45), uppers) == 0


def check_the_treatment_reads_the_interval_from_the_lower_note() -> None:
    fr = walk_frame()
    uppers = [note(1, 57, EP, F(1, 4))]                                 # A3: a chord tone of i
    assert treated_ok(fr, _bass(64), uppers)                           # E4 over A3: a fifth (read from below)
    assert not treated_ok(fr, _bass(62), uppers)                       # D4 over A3: a fourth, no chord tone, on the beat


def check_an_on_beat_bass_dissonant_with_an_upper_chord_tone_is_refused() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 4)), note(1, 69, EP, F(1, 4))]     # E5 and A4: chord tones of i
    assert not treated_ok(fr, _bass(50), uppers)                       # D3: a ninth under E5
    assert not treated_ok(fr, _bass(52), uppers)                       # E3: a fourth under A4 -- a 6/4 on the beat


def check_an_upper_non_chord_tone_carries_its_own_dissonance() -> None:
    fr = walk_frame()
    uppers = [note(0, 74, EP, F(1, 4)), note(0, 72, EP + F(1, 4), F(1, 4)), note(1, 64, EP, F(1, 4))]   # D5-C5 over E4
    assert treated_ok(fr, _bass(45), uppers)                           # A2 under D5: the suspension's own fourth


LAND = F(3)        # the fixture episode's LANDING bar: [3, 7/2) iv (D F A), [7/2, 4) V (E G# B)


def _flute(*pitches: int, at: Fraction = LAND) -> list:
    """Part 0's quavers from *at*."""
    return [note(0, p, at + i * Q, Q) for i, p in enumerate(pitches)]


def check_bobs_landing_bar_untreated_tone_over_the_walk_is_refused() -> None:
    """Bob's BLOCKER, sinfonia C 2 bar 36 (S8.13.19): the lander's C5 D5 | B4 C5 | A4 B4 | E5, beat 3's A4 LEAPT INTO
    from C5 and left UP to B4, struck over the walk's G#2 on V -- a bare minor ninth."""
    fr = walk_frame()
    uppers = _flute(72, 74, 71, 72, 69, 71) + [note(0, 76, LAND + F(3, 4), F(1, 4))]
    assert not treated_ok(fr, _bass(44, at=LAND + F(1, 2)), uppers)        # G#2: Bob's bar
    assert not treated_ok(fr, _bass(40, at=LAND + F(1, 2)), uppers)        # E2: a fourth under it
    assert treated_ok(fr, _bass(45, at=LAND + F(1, 2)), uppers)            # A2: an octave under it
    assert treated_ok(fr, _bass(47, at=LAND + F(1, 4)), uppers)            # beat 2's B4 over B2: an octave, as Bob passed


def check_a_landing_tone_left_by_leap_is_untreated() -> None:
    fr = walk_frame()
    uppers = _flute(72, 74, 72, 71, 69, 76)                                # beat 3's A4 stepped into, left by a fifth
    assert not treated_ok(fr, _bass(44, at=LAND + F(1, 2)), uppers)


def check_a_landing_neighbour_appoggiatura_down_and_any_shape_outside_the_landing_keep_their_exemption() -> None:
    """The refuted fix (S8.13.18) killed the lower neighbour everywhere; S8.13.19 refuses only the landing's
    untreated shapes."""
    fr = walk_frame()
    g_sharp = _bass(44, at=LAND + F(1, 2))
    assert treated_ok(fr, g_sharp, _flute(72, 74, 72, 71, 69, 71, 76))                           # B4 A4 B4: lower neighbour
    assert treated_ok(fr, g_sharp, _flute(72, 74, 71, 72, 69, 68, 76, 74))                       # C5 A4 G#4: resolving down
    outside = _flute(74, 71, 72, at=EP + F(3, 8))                          # D5 B4 C5 over VI: B4 leapt into, left up
    assert treated_ok(fr, _bass(41, at=EP + F(1, 2)), outside)             # F2 under B4: a tritone, the run's own


def check_an_off_beat_bass_chord_tone_arpeggiates_freely() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 4)), note(1, 69, EP, F(1, 4))]
    assert treated_ok(fr, _bass(45, 52), uppers)                       # E3 off the beat: a fourth under A4, a chord tone


def check_an_off_beat_bass_non_chord_tone_must_pass_by_step() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, F(1, 4)), note(1, 69, EP, F(1, 4))]
    assert not treated_ok(fr, _bass(57, 47, 45), uppers)               # B2 entered by a seventh: a fourth under E5
    assert treated_ok(fr, _bass(45, 47, 48), uppers)                   # B2 passing A2 -> C3


def check_parallels_with_an_upper_part_are_estimated_costs_never_refused() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, EP, Q), note(0, 77, EP + Q, Q), note(1, 64, EP, Q), note(1, 65, EP + Q, Q)]
    fifths, free = _walk((7, 45), (8, 46)), _walk((7, 45), (10, 50))   # A2-Bb2 under E4-F4: fifths
    assert hard_ok(fr, [], fifths, uppers)
    assert estimate(fr, [], fifths, uppers) > estimate(fr, [], free, uppers)


def check_bobs_doubled_leading_tone_is_a_cost() -> None:
    fr = walk_frame()
    uppers = [note(0, 68, F(7, 2), F(1, 2))]                            # G#4 over V
    assert doubled_leading(fr, _bass(44, at=F(7, 2)), uppers) == 1     # G#2: the leading tone doubled
    assert doubled_leading(fr, _bass(40, at=F(7, 2)), uppers) == 0     # E2
