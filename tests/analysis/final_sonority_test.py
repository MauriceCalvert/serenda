"""Falsifiable checks for the final-sonority census (#0399).

The census exists to REPLACE a measurement biased by refusing double-stopped movements, so the
cases it must get right are the ones the old reading threw away: a chord whose members are
sounded by one hand at once, and a chord whose bass is still held from earlier while the upper
voices re-attack. It must also be right about what #0399's rule refuses -- a fourth, a sixth, a
seventh, a second above the bass -- because the refusal rate is the whole result.

A movement ending on ONE pitch has no interval to judge and must be ADMITTED, not refused:
#0399's P3 measured that at 22.6% of Bach, so a rule demanding an interval would refuse a fifth
of the corpus outright.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.harmony.final_sonority import (
    ADMITTED_CLASSES, class_tally, final_sonority, shares)

_W: Fraction = Fraction(1)
_H: Fraction = Fraction(1, 2)


def _n(onset: Fraction, duration: Fraction, pitch: int) -> tuple[Fraction, Fraction, int]:
    return (onset, duration, pitch)


def check_the_admitted_classes_are_the_octave_thirds_and_fifth() -> None:
    assert ADMITTED_CLASSES == frozenset({0, 3, 4, 7})
    for refused in (1, 2, 5, 6, 8, 9, 10, 11):
        assert refused not in ADMITTED_CLASSES


def check_a_double_stop_is_two_chord_members_not_a_refusal() -> None:
    """The bias this census exists to remove: one actuator sounding a whole triad."""
    got = final_sonority(notes=[_n(Fraction(0), _W, 57), _n(Fraction(0), _W, 61),
                                _n(Fraction(0), _W, 64)])
    assert (got.bass, got.upper_classes) == (57, (4, 7))
    assert not got.refused and not got.single_pitch


def check_a_bass_held_from_earlier_still_counts_in_the_final_chord() -> None:
    got = final_sonority(notes=[_n(Fraction(0), _W, 45), _n(_H, _H, 69)])
    assert got.onset == _H and got.bass == 45 and got.upper_classes == (0,)


def check_the_final_onset_is_the_latest_one_not_the_longest_note() -> None:
    got = final_sonority(notes=[_n(Fraction(0), _W, 45), _n(_H, Fraction(1, 4), 73)])
    assert got.onset == _H and got.bass == 45


def check_a_note_that_has_already_stopped_is_not_in_the_sonority() -> None:
    got = final_sonority(notes=[_n(Fraction(0), _H, 45), _n(_H, _H, 69)])
    assert got.bass == 69 and got.upper_classes == ()


def check_a_unison_doubled_between_actuators_is_one_chord_member() -> None:
    got = final_sonority(notes=[_n(Fraction(0), _W, 57), _n(Fraction(0), _W, 57)])
    assert got.single_pitch and got.upper_classes == ()


def check_the_rule_refuses_a_fourth_a_sixth_a_seventh_and_a_second() -> None:
    """#0387's actual bug (D5 over A2) and its neighbours."""
    for pitch, name in ((74, "fourth D5"), (77, "minor sixth F5"),
                        (79, "minor seventh G5"), (71, "major second B4")):
        got = final_sonority(notes=[_n(Fraction(0), _W, 45), _n(Fraction(0), _W, pitch)])
        assert got.refused, f"a {name} above the bass must be refused, got {got.upper_classes}"


def check_the_rule_holds_an_octave_a_fifth_and_both_thirds() -> None:
    for pitch in (69, 76, 72, 73):        # A4 octave, E5 fifth, C5 minor tenth, C#5 major tenth
        got = final_sonority(notes=[_n(Fraction(0), _W, 45), _n(Fraction(0), _W, pitch)])
        assert not got.refused, f"{pitch} over 45 must hold, got {got.upper_classes}"


def check_a_single_pitch_ending_is_admitted_and_counted_apart() -> None:
    got = final_sonority(notes=[_n(Fraction(0), _W, 45)])
    assert got.single_pitch and not got.refused
    assert shares([got])["refused_share"] is None, "no interval to judge is not a refusal"
    assert shares([got])["single_pitch_share"] == 1.0


def check_a_share_with_no_denominator_is_none_never_zero() -> None:
    assert shares([]) == {"refused_share": None, "single_pitch_share": None,
                          "admitted_class_share": None}


def check_the_class_tally_counts_every_upper_pitch() -> None:
    triad = final_sonority(notes=[_n(Fraction(0), _W, 45), _n(Fraction(0), _W, 49),
                                  _n(Fraction(0), _W, 52)])
    fourth = final_sonority(notes=[_n(Fraction(0), _W, 45), _n(Fraction(0), _W, 50)])
    tally = class_tally([triad, fourth])
    assert tally[4] == 1 and tally[7] == 1 and tally[5] == 1
    assert sum(tally.values()) == 3
    assert shares([triad, fourth])["admitted_class_share"] == 2 / 3
    assert shares([triad, fourth])["refused_share"] == 0.5
