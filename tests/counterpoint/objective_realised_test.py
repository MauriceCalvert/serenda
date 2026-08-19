"""The realised objective (S15 step-2 ranking): the ear-tuned preferences, both ways.

A stepwise run outscores a wall of repeated notes (the S11.9 audition failure as a
fixture); contrary motion outscores parallel; a re-articulated repeat is priced.
"""
from fractions import Fraction

from common.domain import Note
from counterpoint.objective_realised import objective_score

_METRE: tuple[int, int] = (4, 4)
_Q: Fraction = Fraction(1, 4)


def _line(pitches: list[int], voice: int) -> list[Note]:
    return [Note(pitch=p, onset=_Q * i, duration=_Q, voice=voice, degree=1)
            for i, p in enumerate(pitches)]


def check_stepwise_run_beats_repeated_notes() -> None:
    run = objective_score(_line([60, 62, 64, 65, 67], 0), _METRE)
    wall = objective_score(_line([60, 60, 60, 60, 60], 0), _METRE)
    assert run > wall, (run, wall)


def check_rearticulation_is_priced() -> None:
    moved = objective_score(_line([60, 62], 0), _METRE)
    repeat = objective_score(_line([60, 60], 0), _METRE)
    assert moved > repeat, (moved, repeat)


def check_contrary_beats_parallel() -> None:
    contrary = objective_score(_line([60, 62, 64], 0) + _line([60, 58, 56], 1), _METRE)
    parallel = objective_score(_line([60, 62, 64], 0) + _line([55, 57, 59], 1), _METRE)
    assert contrary > parallel, (contrary, parallel)
