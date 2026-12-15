"""The off-chord beats of a library pair's countersubjects, read from stored lines (subject_dcp_off_chord).

Must-reject: publish 025's countersubject (degrees 6-7-6-5-6-1 under I) sounds three beats off the chord; the first
re-solve's line, holding 6 across beats 2 and 3 from a weak sixteenth, sounds two; degree 1 where a half-bar skeleton
plans V is off it; a suspension held past its first beat counts. Must-pass: a chord-tone line, a suspension of a tone
of V held one beat into I, CS2 added to CS1, and a line longer than its skeleton refused.
"""
from fractions import Fraction

import pytest

from subject_generator.subject_dcp_off_chord import line_off_chord, row_off_chord

_S, _E, _Q = Fraction(1, 16), Fraction(1, 8), Fraction(1, 4)


def _count(degrees: list[int], durations: list[Fraction], skeleton: list[str], rhythm: str = "bar") -> int:
    return line_off_chord(degrees=degrees, durations=durations, skeleton=skeleton, metre=(4, 4),
                          harmonic_rhythm=rhythm)


def check_the_publish_025_countersubject_sounds_three_beats_off() -> None:
    assert _count([6, 7, 6, 5, 6, 1], [_E, _E, _E, _E, _Q, _Q], ["I"]) == 3


def check_a_note_held_into_a_beat_counts() -> None:
    """5, 4, 6 held across beat 2, 5, 4, 6 held across beat 3, 1: the C-A dyad sounds on beats 2 and 3."""
    assert _count([5, 4, 6, 5, 4, 6, 1], [_E, _S, _E, _S, _S, Fraction(5, 16), _Q], ["I"]) == 2


def check_a_chord_tone_line_sounds_nothing_off() -> None:
    assert _count([3, 5, 3, 1], [_Q] * 4, ["I"]) == 0


def check_each_beat_reads_its_own_slot() -> None:
    """Under I then V (half bars): 1 then 3 are tones of I; on beat 3, 5 is a tone of V and 1 is not."""
    assert _count([1, 3, 5, 7], [_Q] * 4, ["I", "V"], "half_bar") == 0
    assert _count([1, 3, 1, 7], [_Q] * 4, ["I", "V"], "half_bar") == 1


def check_a_suspension_is_excused_for_one_beat() -> None:
    """Under V then I: 7 held from beat 2 across the change is a suspension on beat 3 and resolves to 1 on beat 4;
    held on into beat 4 it counts; struck on beat 3 it is no suspension."""
    assert _count([5, 7, 1], [_Q, _Q * 2, _Q], ["V", "I"], "half_bar") == 0
    assert _count([5, 7], [_Q, _Q * 3], ["V", "I"], "half_bar") == 1
    assert _count([5, 2, 7, 1], [_Q] * 4, ["V", "I"], "half_bar") == 1


def check_a_line_past_the_skeleton_is_refused() -> None:
    with pytest.raises(AssertionError):
        _count([1, 3, 5, 1, 3], [_Q] * 5, ["I"])


def check_a_row_adds_cs2_to_cs1() -> None:
    """CS1 holds 6 over beats 1 and 2; CS2 sounds 4 on beats 1 and 2."""
    row: dict = {"harmonic_skeleton": ["I"], "cs_degrees": [6, 1], "cs_durations": ["1/2", "1/2"],
                 "cs2_degrees": [4, 4, 5, 3], "cs2_durations": ["1/4"] * 4}
    frame: dict = {"metre": [4, 4], "harmonic_rhythm": "bar"}
    assert row_off_chord(row, frame=frame) == 2 + 2
    assert row_off_chord({**row, "cs2_degrees": None}, frame=frame) == 2
    assert row_off_chord({"cs_degrees": None}, frame={}) == 0, "no countersubject line, nothing sounds off"
