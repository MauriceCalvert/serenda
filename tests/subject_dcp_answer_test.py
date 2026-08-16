"""Tests for the optimal-answer chooser (subject_dcp_answer).

The catalogue answers a subject with the REAL answer by default, choosing the
TONAL answer only when the subject emphasises the dominant in its HEAD. The
falsifier: a subject that reaches the dominant only in its BODY keeps the real
answer (the earlier "any dominant note -> tonal" rule over-picked tonal).
"""
from fractions import Fraction

from subject_generator.subject_dcp_answer import optimal_answer

_Q = [Fraction(1, 4)] * 8


def check_body_dominant_keeps_the_real_answer() -> None:
    """Opens on the tonic, reaches the dominant only mid-phrase -> real answer,
    no mutations."""
    a = optimal_answer(
        subject_degrees=[1, 3, 5, 3, 6, 5, 3, 1], subject_durations=_Q,
        opening_degree=1, home_key="Cm",
    )
    assert a.optimal == "real", a
    assert a.mutations == [], a
    assert a.alternative == "tonal", a


def check_head_dominant_leap_takes_the_tonal_answer() -> None:
    """A tonic->dominant head leap (1->5 in the first two notes) takes the tonal
    answer, and the mutations mark where it departs from the real answer."""
    a = optimal_answer(
        subject_degrees=[1, 5, 4, 3, 2, 1, 7, 1], subject_durations=_Q,
        opening_degree=1, home_key="C",
    )
    assert a.optimal == "tonal", a
    assert a.mutations, a
    assert a.alternative == "real", a


def check_dominant_opening_takes_the_tonal_answer() -> None:
    """A subject opening ON the dominant (opening_degree 5) always takes tonal."""
    a = optimal_answer(
        subject_degrees=[5, 6, 5, 4, 3, 2, 1, 7], subject_durations=_Q,
        opening_degree=5, home_key="C",
    )
    assert a.optimal == "tonal", a


def check_answer_length_matches_the_subject() -> None:
    a = optimal_answer(
        subject_degrees=[1, 2, 3, 4], subject_durations=[Fraction(1, 4)] * 4,
        opening_degree=1, home_key="C",
    )
    assert len(a.degrees) == 4, a
