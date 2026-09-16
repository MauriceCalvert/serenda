# Degree convention: 1-based (tonic=1, leading tone=7)

"""The answer-type derivation the compose + sweep paths share (counterpoint.answer).

A subject calls for a TONAL answer when its head holds a STRUCTURAL dominant: a degree 5 that
opens the subject or is touched by a leap. A 5 reached and left by step is a scale note and the
subject is answered REAL (Bach: 3 of 50 passing 5s mutated, 12 of 14 opening 5s). A dominant
note reached after the head does not trigger tonal either.
"""
import pytest

from counterpoint.answer import answer_steps, derive_answer_type, tonal_notes


def check_dominant_opening_is_tonal() -> None:
    """A subject opening on the dominant is always answered tonally, even when it then steps."""
    assert derive_answer_type(subject_degrees=[5, 4, 3, 2, 1], subject_pitch_levels=[0, -1, -2, -3, -4]) == "tonal"


def check_tonic_opening_with_a_leap_to_the_dominant_in_the_head_is_tonal() -> None:
    """A tonic-opening subject that leaps to the dominant inside its head takes a tonal answer."""
    assert derive_answer_type(subject_degrees=[1, 5, 4, 3], subject_pitch_levels=[0, 4, 3, 2]) == "tonal"


def check_tonic_opening_plain_head_is_real() -> None:
    """A tonic-opening subject whose head never sounds the dominant takes a real answer."""
    assert derive_answer_type(subject_degrees=[1, 3, 2, 1], subject_pitch_levels=[0, 2, 1, 0]) == "real"


def check_dominant_note_after_the_head_is_still_real() -> None:
    """A dominant note reached AFTER the two-note head does not trigger a tonal answer."""
    assert derive_answer_type(subject_degrees=[1, 2, 5, 3], subject_pitch_levels=[0, 1, 4, 2]) == "real"


def check_a_passing_dominant_in_the_head_is_real() -> None:
    """REJECT the former rule: a head running up the scale THROUGH its dominant (1 2 3 4 5 6) was
    answered tonal, turning 4-5-6 into a repeated note and a chromatic slide (bar 2 of every seed-1000
    minor invention, blind Bob 2026-09-16). The passing 5 is a scale note: the answer is real."""
    degrees, levels = [1, 2, 3, 4, 5, 6, 2, 5], [0, 1, 2, 3, 4, 5, 1, 4]
    assert tonal_notes(degrees, levels, head_len=6) == frozenset()
    assert derive_answer_type(subject_degrees=degrees, subject_pitch_levels=levels, head_len=6) == "real"


def check_only_the_structural_dominant_takes_the_fourth() -> None:
    """REJECT the former rule, which moved every head note of degree 5, 6 or 7 to the fourth: the
    neighbours of a mutated 5 keep the real fifth (Bach's BWV 866 5 6 5 answered 1 3 1)."""
    steps = answer_steps(subject_degrees=[5, 6, 5, 1, 3], subject_pitch_levels=[4, 5, 4, 0, 2],
                         answer_type="tonal", head_len=5)
    assert steps == [3, 4, 3, 4, 4], steps


def check_a_tonal_answer_without_a_structural_dominant_is_refused() -> None:
    """Asking for a tonal answer to a subject with nothing to mutate is a caller bug (must-reject)."""
    with pytest.raises(AssertionError):
        answer_steps(subject_degrees=[1, 2, 3, 4, 5, 6], subject_pitch_levels=[0, 1, 2, 3, 4, 5],
                     answer_type="tonal", head_len=6)


def check_mismatched_degrees_and_levels_are_refused() -> None:
    with pytest.raises(AssertionError):
        tonal_notes([1, 5, 3], [0, 4], head_len=2)
