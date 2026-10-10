"""A part is spelled as its LINE plus its chord MEMBERS (output.score_spelling; G3d design S7.3).

`spell_voice`'s two neighbour rules read a voice as a melody. Fed every note of a chording voice, they read a
co-onset member as a melodic neighbour. The MUST-REJECT fixture is the respell that produced: a bII member D-flat
followed by a D respelled C-sharp. The accepted twin: a line's repeated pitch is held across a co-onset member.
"""
from fractions import Fraction

import pytest

from common.domain import Note
from common.testing.dto_builders import a_note
from output.score_spelling import spell_part
from output.spelling import spell_member, spell_voice

_f = Fraction


def check_a_flat_member_is_not_respelled_sharp_by_the_next_chord() -> None:
    # bII in C: an F3 line note with a D-flat member (degree 2, sounding a semitone under its letter's natural),
    # then a D4. Through spell_voice as one melody the D-flat "resolved up" into the D and printed C#.
    notes = [a_note(pitch=53, onset=_f(0), duration=_f(1, 4), voice=1, degree=4),
             a_note(pitch=61, onset=_f(0), duration=_f(1, 4), voice=1, degree=2),
             a_note(pitch=62, onset=_f(1, 4), duration=_f(1, 4), voice=1, degree=2)]
    assert spell_part(notes=notes, voice=1) == [("F", 0, 3), ("D", -1, 4), ("D", 0, 4)]
    as_melody = spell_voice(midis=[n.pitch for n in notes], degrees=[n.degree for n in notes],
                            local_keys=[n.local_key for n in notes], onsets=[n.onset for n in notes], voice=1)
    assert as_melody[1] == ("C", 1, 4), "the twin: the pre-G3d whole-voice reading respelled the member C#"


def check_a_repeated_line_pitch_is_held_across_a_co_onset_member() -> None:
    # A right-hand line E-flat4 (a chromatic carrying E's degree), repeated under a grip tone C4, then E4. As one
    # melody the grip tone sat between the two E-flats and broke the repeated-pitch hold: the second one "resolved
    # up" into the E and printed D#. As a line it is held: E-flat, E-flat.
    line_1 = a_note(pitch=63, onset=_f(0), duration=_f(1, 4), voice=0, degree=3)
    grip = Note(pitch=60, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=1, local_key="C", grip=True)
    line_2 = a_note(pitch=63, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=3)
    line_3 = a_note(pitch=64, onset=_f(1, 2), duration=_f(1, 4), voice=0, degree=3)
    notes = [line_1, grip, line_2, line_3]
    spelled = spell_part(notes=notes, voice=0)
    assert spelled[0] == spelled[2] == ("E", -1, 4)
    assert spelled[1] == ("C", 0, 4)
    as_melody = spell_voice(midis=[n.pitch for n in notes], degrees=[n.degree for n in notes],
                            local_keys=[n.local_key for n in notes], onsets=[n.onset for n in notes], voice=0)
    assert as_melody[2] == ("D", 1, 4), "the twin: the member broke the hold in the whole-voice reading"


def check_a_chordless_voice_spells_exactly_as_spell_voice() -> None:
    notes = [a_note(pitch=p, onset=_f(k, 8), duration=_f(1, 8), voice=0, degree=d)
             for k, (p, d) in enumerate(zip([60, 61, 62, 63, 64, 64], [1, 2, 2, 3, 3, 3]))]
    assert spell_part(notes=notes, voice=0) == spell_voice(
        midis=[n.pitch for n in notes], degrees=[n.degree for n in notes],
        local_keys=[n.local_key for n in notes], onsets=[n.onset for n in notes], voice=0)


def check_a_note_of_another_voice_is_refused() -> None:
    with pytest.raises(AssertionError, match="one voice"):
        spell_part(notes=[a_note(voice=0), a_note(voice=1, onset=_f(1, 4))], voice=0)


def check_a_member_without_its_key_is_refused() -> None:
    with pytest.raises(AssertionError, match="degree and key"):
        spell_member(midi=61, degree=2, local_key=None, onset=_f(0), voice=0)
