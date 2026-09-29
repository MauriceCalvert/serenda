# Degree convention: 1-based (tonic=1, leading tone=7)

"""The answer as an exact transposition (#0436, operator ruling 2026-09-16, option 1): its contour follows the
steps it takes, its accidentals make every note a perfect fifth or fourth above its subject note; the countersubject
transported against it carries the same at the fifth and the home key's own step at the fourth (operator ruling
2026-09-29, "Stay in the home key"); the exposition's answer entry is planned in the dominant (formal_planner_test)."""
import dataclasses
from fractions import Fraction

import pytest

from common.domain import SubjectZones
from common.testing.dto_builders import a_pair
from counterpoint.answer import generate_answer
from counterpoint.answer_transposition import answer_alterations, exact_alterations, second_entry
from theory.harmony import answer_pitch_levels

_Q5 = [Fraction(1, 4)] * 5


def check_a_tonal_answer_keeps_its_subjects_contour() -> None:
    """REJECT the octave jump: subject 1 5 3 2 1 rises a fifth to its dominant, which the tonal answer states a fourth
    up from its own opening (5 -> 1). The contour rises a fourth (+3), not a tenth (+10, the nearest-wrap rule)."""
    answer = generate_answer([1, 5, 3, 2, 1], [0, 4, 2, 1, 0], _Q5, "tonal")[0]
    assert answer == [5, 1, 7, 6, 5]
    assert answer_pitch_levels([1, 5, 3, 2, 1], answer, [0, 4, 2, 1, 0]) == [0, 3, 2, 1, 0]


def check_a_real_answer_takes_the_dominants_raised_fourth() -> None:
    """In C the subject's B is answered by F#, not F (Bach: 44 of 45 major leading tones)."""
    assert answer_alterations(subject_degrees=[1, 7, 1, 2, 3], subject_pitch_levels=[0, -1, 0, 1, 2],
                              subject_alteration=None, answer_type="real", head_len=2,
                              key="C") == [0, 1, 0, 0, 0]


def check_a_minor_answer_raises_its_own_leading_tone() -> None:
    """In A minor the raised G# is answered by D#, and the natural B by F# -- the dominant minor's own tones."""
    assert answer_alterations(subject_degrees=[1, 7, 1, 2, 3], subject_pitch_levels=[0, -1, 0, 1, 2],
                              subject_alteration=[0, 1, 0, 0, 0], answer_type="real",
                              head_len=2, key="Am") == [0, 1, 0, 1, 0]


def check_an_octave_answer_keeps_the_subjects_spelling() -> None:
    assert answer_alterations(subject_degrees=[1, 7, 1], subject_pitch_levels=[0, -1, 0],
                              subject_alteration=[0, 1, 0], answer_type="octave", head_len=2,
                              key="Am") == [0, 1, 0]


def check_a_step_that_is_not_a_fifth_or_a_fourth_is_refused() -> None:
    with pytest.raises(AssertionError, match="not a fifth"):
        exact_alterations(degrees=[1, 2], pitch_levels=[0, 1], alterations=None, steps=[4, 2], key="C")


def check_the_second_entry_transports_the_countersubjects_accidentals() -> None:
    """The countersubject's B under the subject's D answers as F# under the answer's A: one key for both lines."""
    q = [Fraction(1, 4)] * 3
    pair = a_pair(subject_degrees=[1, 2, 3], subject_durations=q, subject_pitch_levels=[0, 1, 2],
                  answer_degrees=generate_answer([1, 2, 3], [0, 1, 2], q, "real")[0], answer_durations=q,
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


def check_a_countersubject_note_under_the_fourth_takes_the_home_keys_step() -> None:
    """REJECT the exact fourth for the countersubject (operator ruling 2026-09-29, *"Stay in the home key"*): in C its F
    answered at the fourth is B, not B flat (the lowered seventh over the subdominant). A note at the fifth keeps the
    exact fifth: its B is answered F#. The ANSWER's own rule is unchanged: exact_alterations still gives B flat."""
    from counterpoint.answer_transposition import countersubject_alterations
    line = dict(degrees=[4, 7], pitch_levels=[0, 3], alterations=None, steps=[3, 4], key="C")
    assert exact_alterations(**line) == [-1, 1]
    assert countersubject_alterations(**line) == [0, 1]


def check_a_minor_countersubject_under_the_fourth_stays_in_the_home_key() -> None:
    """REJECT the raised third and the lowered second in A minor: the countersubject's G# answered at the fourth is C
    (not C#), its F is B (not B flat) -- the home key's own steps, so the line under the fourth run is all diatonic."""
    from counterpoint.answer_transposition import countersubject_alterations
    line = dict(degrees=[7, 6], pitch_levels=[0, -1], alterations=[1, 0], steps=[3, 3], key="Am")
    assert exact_alterations(**line) == [1, -1]
    assert countersubject_alterations(**line) is None


def check_the_second_entry_sounds_the_home_keys_step_under_the_fourth() -> None:
    """ACCEPT: a tonal answer in C whose head's G is answered by C (the fourth); the countersubject's F, sounding
    against that G, sounds B natural against the answer's C -- where the exact fourth gave B flat."""
    q = [Fraction(1, 4)] * 4
    pair = a_pair(subject_degrees=[5, 3, 2, 1], subject_durations=q, subject_pitch_levels=[0, -2, -3, -4],
                  answer_degrees=generate_answer([5, 3, 2, 1], [0, -2, -3, -4], q, "tonal", head_len=1)[0],
                  answer_durations=q, answer_type="tonal", home_key="C", metre=(4, 4),
                  zones=SubjectZones(kopfmotiv_end=1, fortspinnung_end=3, kadenz_end=4, codetta_end=None),
                  cs1_degrees=[4, 5, 7, 1], cs1_durations=q, cs1_pitch_levels=[0, 1, 3, 4])
    assert pair.answer_degrees == [1, 7, 6, 5]
    (_answer, (cs_degrees, _durations, _levels, alteration)) = second_entry(pair)
    assert cs_degrees == [7, 2, 4, 5]
    assert alteration == [0, 0, 1, 0]
