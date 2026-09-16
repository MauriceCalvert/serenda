# Degree convention: 1-based (tonic=1, leading tone=7)

"""The answer as an exact transposition (#0436, operator ruling 2026-09-16, option 1): its contour follows the
steps it takes, its accidentals make every note a perfect fifth or fourth above its subject note, the countersubject
transported against it carries the same; the exposition's answer entry is planned in the dominant (formal_planner_test)."""
import dataclasses
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_pair
from counterpoint.answer import generate_answer
from counterpoint.answer_transposition import answer_alterations, exact_alterations, second_entry
from theory.harmony import answer_pitch_levels

_Q5 = [Fraction(1, 4)] * 5


def check_a_tonal_answer_keeps_its_subjects_contour() -> None:
    """REJECT the octave jump: subject 1 5 3 2 1 rises a fifth to its dominant, which the tonal answer states a fourth
    up from its own opening (5 -> 1). The contour rises a fourth (+3), not a tenth (+10, the nearest-wrap rule)."""
    answer = generate_answer([1, 5, 3, 2, 1], _Q5, "tonal", 1)[0]
    assert answer == [5, 1, 7, 6, 5]
    assert answer_pitch_levels([1, 5, 3, 2, 1], answer, [0, 4, 2, 1, 0]) == [0, 3, 2, 1, 0]


def check_a_real_answer_takes_the_dominants_raised_fourth() -> None:
    """In C the subject's B is answered by F#, not F (Bach: 44 of 45 major leading tones)."""
    assert answer_alterations(subject_degrees=[1, 7, 1, 2, 3], subject_pitch_levels=[0, -1, 0, 1, 2],
                              subject_alteration=None, answer_type="real", opening_degree=1, head_len=2,
                              key="C") == [0, 1, 0, 0, 0]


def check_a_minor_answer_raises_its_own_leading_tone() -> None:
    """In A minor the raised G# is answered by D#, and the natural B by F# -- the dominant minor's own tones."""
    assert answer_alterations(subject_degrees=[1, 7, 1, 2, 3], subject_pitch_levels=[0, -1, 0, 1, 2],
                              subject_alteration=[0, 1, 0, 0, 0], answer_type="real", opening_degree=1,
                              head_len=2, key="Am") == [0, 1, 0, 1, 0]


def check_an_octave_answer_keeps_the_subjects_spelling() -> None:
    assert answer_alterations(subject_degrees=[1, 7, 1], subject_pitch_levels=[0, -1, 0],
                              subject_alteration=[0, 1, 0], answer_type="octave", opening_degree=1, head_len=2,
                              key="Am") == [0, 1, 0]


def check_a_step_that_is_not_a_fifth_or_a_fourth_is_refused() -> None:
    with pytest.raises(AssertionError, match="not a fifth"):
        exact_alterations(degrees=[1, 2], pitch_levels=[0, 1], alterations=None, steps=[4, 2], key="C")


def check_the_second_entry_transports_the_countersubjects_accidentals() -> None:
    """The countersubject's B under the subject's D answers as F# under the answer's A: one key for both lines."""
    q = [Fraction(1, 4)] * 3
    pair = a_pair(subject_degrees=[1, 2, 3], subject_durations=q, subject_pitch_levels=[0, 1, 2],
                  answer_degrees=generate_answer([1, 2, 3], q, "real", 1)[0], answer_durations=q,
                  cs1_degrees=[5, 7, 1], cs1_durations=q, cs1_pitch_levels=[0, 2, 3],
                  answer_type="real", home_key="C", metre=(4, 4))
    (_, _, _, a_alt), (c_deg, _, _, c_alt) = second_entry(pair)
    assert a_alt is None and c_deg == [2, 4, 5] and c_alt == [0, 1, 0]
    octave = dataclasses.replace(pair, answer_type="octave", answer_degrees=[1, 2, 3])
    assert second_entry(octave)[1][0] == [5, 7, 1]



def check_the_answer_step_runs_mark_each_change_of_step() -> None:
    """Subject 1 5 3 2 1: its head's 5 is answered at the fourth (step 3), everything else at the fifth -- three runs.
    A real answer is one run; an octave answer has none."""
    from counterpoint.answer_transposition import answer_step_runs
    tonal = a_pair(subject_degrees=[1, 5, 3, 2, 1], subject_durations=_Q5, subject_pitch_levels=[0, 4, 2, 1, 0],
                   answer_degrees=[5, 1, 7, 6, 5], answer_durations=_Q5, answer_type="tonal",
                   home_key="C", metre=(4, 4))
    assert answer_step_runs(tonal) == ((Fraction(0), 4), (Fraction(1, 4), 3), (Fraction(1, 2), 4))
    assert answer_step_runs(dataclasses.replace(tonal, answer_type="real")) == ((Fraction(0), 4),)
    assert answer_step_runs(dataclasses.replace(tonal, answer_type="octave")) == ()
