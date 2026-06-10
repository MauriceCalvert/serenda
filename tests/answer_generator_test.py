"""Tests for src.answer_generator."""
import pytest
from fractions import Fraction

from subject_generator.answer_generator import generate_answer, _find_mutation_point

_D = [Fraction(1, 4)]  # shorthand for a single quarter-note duration


def _durs(n: int) -> list[Fraction]:
    return [Fraction(1, 4)] * n


def check_real_answer_all_up_fifth() -> None:
    subject_degrees = [1, 2, 3, 2, 1]
    answer_degrees, _ = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=_durs(len(subject_degrees)),
        answer_type="real",
        opening_degree=1,
        subject_modulates=False,
        answer_key_path=None,
        home_key="C",
    )
    assert answer_degrees == [5, 6, 7, 6, 5]


def check_real_answer_durations_unchanged() -> None:
    subject_degrees = [1, 2, 3, 2, 1]
    subject_durations = [Fraction(1, 4), Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)]
    _, answer_durations = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_type="real",
        opening_degree=1,
        subject_modulates=False,
        answer_key_path=None,
        home_key="C",
    )
    assert answer_durations == subject_durations


def check_tonal_answer_opening_degree_1() -> None:
    subject_degrees = [1, 2, 3, 5, 4, 3]
    answer_degrees, _ = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=_durs(len(subject_degrees)),
        answer_type="tonal",
        opening_degree=1,
        subject_modulates=False,
        answer_key_path=None,
        home_key="C",
    )
    assert answer_degrees == [5, 6, 7, 1, 7, 6]


def check_tonal_answer_opening_degree_5() -> None:
    subject_degrees = [5, 6, 7, 4, 3]
    answer_degrees, _ = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=_durs(len(subject_degrees)),
        answer_type="tonal",
        opening_degree=5,
        subject_modulates=False,
        answer_key_path=None,
        home_key="G",
    )
    assert answer_degrees == [1, 2, 3, 1, 7]


def check_tonal_answer_durations_unchanged() -> None:
    subject_degrees = [1, 2, 3, 5, 4, 3]
    subject_durations = [Fraction(1, 4)] * len(subject_degrees)
    _, answer_durations = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_type="tonal",
        opening_degree=1,
        subject_modulates=False,
        answer_key_path=None,
        home_key="C",
    )
    assert answer_durations == subject_durations


def check_answer_degrees_in_range() -> None:
    subject_degrees = [1, 2, 3, 5, 4, 3]
    answer_degrees, _ = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=_durs(len(subject_degrees)),
        answer_type="tonal",
        opening_degree=1,
        subject_modulates=False,
        answer_key_path=None,
        home_key="C",
    )
    for deg in answer_degrees:
        assert 1 <= deg <= 7


def check_find_mutation_point_opening_1() -> None:
    degrees = [1, 2, 5, 4]
    assert _find_mutation_point(degrees=degrees, opening_degree=1) == 2


def check_find_mutation_point_opening_5() -> None:
    degrees = [5, 6, 3, 2]
    assert _find_mutation_point(degrees=degrees, opening_degree=5) == 2


def check_find_mutation_point_no_crossing() -> None:
    degrees = [1, 2, 3, 2]
    assert _find_mutation_point(degrees=degrees, opening_degree=1) == 4


def check_precondition_mismatched_lengths() -> None:
    with pytest.raises(ValueError):
        generate_answer(
            subject_degrees=[1, 2, 3],
            subject_durations=[Fraction(1, 4), Fraction(1, 4)],
            answer_type="real",
            opening_degree=1,
            subject_modulates=False,
            answer_key_path=None,
            home_key="C",
        )


def check_precondition_bad_answer_type() -> None:
    with pytest.raises(ValueError):
        generate_answer(
            subject_degrees=[1, 2, 3],
            subject_durations=_durs(3),
            answer_type="partial",
            opening_degree=1,
            subject_modulates=False,
            answer_key_path=None,
            home_key="C",
        )


def check_precondition_bad_opening_degree() -> None:
    with pytest.raises(ValueError):
        generate_answer(
            subject_degrees=[1, 2, 3],
            subject_durations=_durs(3),
            answer_type="real",
            opening_degree=3,
            subject_modulates=False,
            answer_key_path=None,
            home_key="C",
        )


def check_subject_modulates_requires_answer_key_path() -> None:
    with pytest.raises(ValueError):
        generate_answer(
            subject_degrees=[1, 2, 3],
            subject_durations=_durs(3),
            answer_type="tonal",
            opening_degree=1,
            subject_modulates=True,
            answer_key_path=None,
            home_key="C",
        )


def check_no_modulation_forbids_answer_key_path() -> None:
    with pytest.raises(ValueError):
        generate_answer(
            subject_degrees=[1, 2, 3],
            subject_durations=_durs(3),
            answer_type="tonal",
            opening_degree=1,
            subject_modulates=False,
            answer_key_path=["C", "G"],
            home_key="C",
        )
