# Degree convention: 1-based (tonic=1, leading tone=7)

"""The answer-type derivation the compose + sweep paths share (counterpoint.answer).

A subject calls for a TONAL answer when its head holds a STRUCTURAL dominant: a degree 5 that
opens the subject or is touched by a leap. A 5 reached and left by step is a scale note and the
subject is answered REAL (Bach: 3 of 50 passing 5s mutated, 12 of 14 opening 5s). A dominant
note reached after the head does not trigger tonal either.

And the mutation may never FLATTEN the subject's rising step into a repeated note (#0510,
2026-09-21): Bach begins a fourth run on a rising step in 0 of 26 runs
(`data/mined/_corpus/tonal_answer.yaml`), so a run that would be entered on one is dropped and
the climb is answered real. Its MIRROR -- a run left on a falling step -- is deliberately kept,
because blind Bob approved our unrepaired form of it; the fixtures below pin both sides.
"""
import pytest

from counterpoint.answer import answer_steps, derive_answer_type, flattens, tonal_notes


def _answer_levels(levels: list[int], steps: list[int]) -> list[int]:
    """The answer's realised contour: each subject level moved by the step that answers it."""
    return [level + step for level, step in zip(levels, steps)]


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


def check_a_climb_to_the_dominant_is_answered_real() -> None:
    """MUST-REJECT fixture for #0510: `C D E F G | B D` climbs by step to its dominant and leaves
    it by a leap, so the 5 is not PASSING and the old rule mutated it -- answering G A B C **C**,
    the crest repeating the note before it. Blind Bob: *"on the step where the tune should crest,
    it repeats the note it just sang instead. The stair isn't there."* No run may be entered on a
    rising step, and none reaches back over the climb, so the whole answer is real."""
    degrees, levels = [1, 2, 3, 4, 5, 7, 2], [0, 1, 2, 3, 4, -1, 1]
    assert tonal_notes(degrees, levels, head_len=5) == frozenset()
    assert derive_answer_type(subject_degrees=degrees, subject_pitch_levels=levels, head_len=5) == "real"


def check_the_answered_climb_keeps_every_step_it_climbed() -> None:
    """The point of the fix, stated as the ear hears it: no two adjacent answer notes repeat
    where the subject moved. Falsifiable -- the old set {4} fails this same assertion."""
    degrees, levels = [1, 2, 3, 4, 5, 7, 2], [0, 1, 2, 3, 4, -1, 1]
    answer_type = derive_answer_type(subject_degrees=degrees, subject_pitch_levels=levels, head_len=5)
    answered = _answer_levels(levels, answer_steps(
        subject_degrees=degrees, subject_pitch_levels=levels, answer_type=answer_type, head_len=5))
    flat = [i for i in range(1, len(levels))
            if levels[i] != levels[i - 1] and answered[i] == answered[i - 1]]
    assert not flat, f"the answer repeats a note the subject moved from, at {flat}: {answered}"
    assert flattens(levels, frozenset({4}), 4), "the rejected set must be detected as flattening"


def check_a_dominant_reached_by_a_rising_step_mid_head_is_dropped() -> None:
    """The same clause one note earlier: a 5 stepped up into and left by a leap (library row
    `subject_C_14_31`) can start no run, so the head holds no mutable structural dominant."""
    degrees, levels = [1, 3, 4, 5, 3, 3, 7], [0, 2, 3, 4, 2, 2, -1]
    assert tonal_notes(degrees, levels, head_len=4) == frozenset()


def check_a_dominant_opening_a_stepwise_descent_still_mutates() -> None:
    """The control that must NOT move: `prize_C_17_00`, whose 5 4 3 2 1 head is answered
    1 1 7 6 5, was read blind by Bob as *"a correct tonal answer ... Orthodox, and right"*
    (2026-09-20). The opening note carries no entry boundary, and the run is not carried forward
    over the falling step, so the approved cell is untouched."""
    degrees, levels = [5, 4, 3, 2, 1, 6, 7], [0, -1, -2, -3, -4, 1, 2]
    assert tonal_notes(degrees, levels, head_len=4) == frozenset({0})


def check_a_dominant_reached_by_a_leap_still_mutates() -> None:
    """The clause reaches only a RISING step into the run: a 5 leapt to keeps its fourth."""
    assert tonal_notes([1, 5, 4, 3], [0, 4, 3, 2], head_len=2) == frozenset({1})


def check_a_falling_step_into_the_fourth_is_not_flattening() -> None:
    """Entering the fourth NARROWS the interval by a step, so only a RISING step flattens: the
    BWV 866 shape 5 6 5, whose second 5 is stepped DOWN into, keeps both fourths (1 3 1)."""
    levels = [4, 5, 4, 0, 2]
    assert not flattens(levels, frozenset({0, 2}), 2)
    assert tonal_notes([5, 6, 5, 1, 3], levels, head_len=5) == frozenset({0, 2})
