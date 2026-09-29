# Degree convention: 1-based (tonic=1, leading tone=7)

"""The countersubject carried onto a TONAL answer (counterpoint.answer_countersubject, 2026-09-29): a note takes the
fourth only when attacked under a fourth run and stressed there -- its metrically strongest sounding point, the onset
on a tie -- and the fifth everywhere else."""
from fractions import Fraction

from common.domain import SubjectZones
from common.testing.dto_builders import a_pair
from counterpoint.answer import answer_shift_map, generate_answer
from counterpoint.answer_countersubject import countersubject_steps, metric_weight
from counterpoint.answer_transposition import second_entry

_S, _E, _Q, _H = Fraction(1, 16), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)
_FOUR_FOUR = (4, 4)


def check_the_metre_ranks_the_bar_line_first() -> None:
    assert [metric_weight(t, _FOUR_FOUR) for t in (Fraction(0), _H, _Q, _E, _S)] == [4, 3, 2, 1, 0]
    assert metric_weight(Fraction(1), _FOUR_FOUR) == 4


def check_a_note_held_from_a_half_beat_into_the_beat_takes_the_beats_step() -> None:
    """REJECT the onset's step: attacked on the half-beat under the note answered at the fourth and held into beat 2,
    where the answer is back at the fifth, the note is heard against beat 2 and takes the fifth."""
    shift_map = answer_shift_map([_E, _E, Fraction(3, 4)], [4, 3, 4])
    assert countersubject_steps(durations=[_E, _Q, Fraction(5, 8)], shift_map=shift_map, metre=_FOUR_FOUR) == [4, 4, 4]


def check_a_note_attacked_on_the_downbeat_keeps_its_onsets_step() -> None:
    """The downbeat outranks the beat the answer's step changes on: the fourth, the certified vertical kept."""
    shift_map = answer_shift_map([_Q, Fraction(3, 4)], [3, 4])
    assert countersubject_steps(durations=[_H, _H], shift_map=shift_map, metre=_FOUR_FOUR) == [3, 4]


def check_a_note_attacked_at_the_fifth_is_never_pulled_into_the_fourth() -> None:
    """REJECT the pull-back: attacked on the half-beat at the fifth and held into beat 2, where the answer's step turns
    to the fourth, the note keeps the fifth -- the planner keys its harmony at its onset, in the dominant."""
    shift_map = answer_shift_map([_Q, _Q, _H], [4, 3, 4])
    assert countersubject_steps(durations=[_E, _Q, Fraction(5, 8)], shift_map=shift_map, metre=_FOUR_FOUR) == [4, 4, 4]


def check_a_note_wholly_under_the_fourth_takes_the_fourth() -> None:
    shift_map = answer_shift_map([_E, _E, Fraction(3, 4)], [4, 3, 4])
    assert countersubject_steps(durations=[_E, _E, Fraction(3, 4)], shift_map=shift_map,
                                metre=_FOUR_FOUR) == [4, 3, 4]


def check_a_tie_keeps_the_onset() -> None:
    """Attacked on beat 2 under the fourth and held across beat 4's change to the fifth: two beats, the onset's."""
    shift_map = answer_shift_map([_Q, _H, _Q], [4, 3, 4])
    assert countersubject_steps(durations=[_Q, Fraction(3, 4)], shift_map=shift_map, metre=_FOUR_FOUR) == [4, 3]


def check_the_countersubject_keeps_its_shape_against_the_tonal_answer() -> None:
    """REJECT F#5 C5 C#5 (the G's onset read under the answer's mutated A: a C natural reached by a tritone and left
    by a chromatic semitone). The G is held into beat 2 and takes the fifth: F# D C# A C# F#, every note in D."""
    degrees, levels = [1, 1, 5, 5, 6, 6, 3, 3, 3, 1], [0, 0, 4, 4, -2, -2, 2, 2, 2, 0]
    durations = [_S] * 8 + [_Q, _Q]
    pair = a_pair(subject_degrees=degrees, subject_durations=durations, subject_pitch_levels=levels,
                  answer_degrees=generate_answer(degrees, levels, durations, "tonal", head_len=4)[0],
                  answer_durations=durations, answer_type="tonal",
                  zones=SubjectZones(kopfmotiv_end=4, fortspinnung_end=8, kadenz_end=10, codetta_end=None),
                  cs1_degrees=[6, 4, 3, 1, 3, 6], cs1_durations=[_E, _Q, _E, _Q, _E, _E],
                  cs1_pitch_levels=[0, -2, -3, -5, -3, 0], home_key="D")
    assert pair.answer_degrees == [5, 5, 1, 1, 3, 3, 7, 7, 7, 5]
    (_answer, (cs_degrees, _durations, cs_levels, alteration)) = second_entry(pair)
    assert cs_degrees == [3, 1, 7, 5, 7, 3]
    assert cs_levels == [0, -2, -3, -5, -3, 0]
    assert alteration is None
