"""theory.tempo_seconds.seconds_of: the breath clock, the one declared L028 site (stage BR).

Exact Fractions at the Q1 tempi -- the expected values are written by hand from "a whole is four quarters, a minute
sixty seconds" -- and the fixtures it must refuse: a tempo of 0 or less, a negative duration, a float duration (a
float would decide a breath at exactly 30 s by rounding). E008: no past output is read.
"""
from fractions import Fraction

import pytest

from theory.tempo_seconds import seconds_of


@pytest.mark.parametrize(("duration", "tempo_bpm", "seconds"), [
    (Fraction(1, 4), 59, Fraction(60, 59)),        # a crotchet at 59
    (Fraction(1, 2), 64, Fraction(15, 8)),          # a minim at 64 (2/2's felt beat)
    (Fraction(3, 8), 84, Fraction(15, 14)),         # a dotted crotchet at 84 (6/8's felt beat)
    (Fraction(1, 2), 93, Fraction(40, 31)),         # his exemplar's span: two crotchets at 93
    (Fraction(3, 4), 132, Fraction(15, 11)),        # a 6/8 bar at 132
    (Fraction(0), 93, Fraction(0)),
])
def check_seconds_are_exact_at_the_q1_tempi(duration: Fraction, tempo_bpm: int, seconds: Fraction) -> None:
    got = seconds_of(duration=duration, tempo_bpm=tempo_bpm)
    assert isinstance(got, Fraction) and got == seconds


def check_thirty_seconds_is_exact() -> None:
    """93/8 whole notes at crotchet = 93 last exactly 30 s; one demisemiquaver less does not."""
    assert seconds_of(duration=Fraction(93, 8), tempo_bpm=93) == 30
    assert seconds_of(duration=Fraction(93, 8) - Fraction(1, 32), tempo_bpm=93) < 30


@pytest.mark.parametrize("tempo_bpm", [0, -60])
def check_a_tempo_of_zero_or_less_is_refused(tempo_bpm: int) -> None:
    with pytest.raises(AssertionError, match="positive whole quarter bpm"):
        seconds_of(duration=Fraction(1, 4), tempo_bpm=tempo_bpm)


def check_a_negative_duration_is_refused() -> None:
    with pytest.raises(AssertionError, match="non-negative Fraction"):
        seconds_of(duration=Fraction(-1, 4), tempo_bpm=93)


def check_a_float_duration_is_refused() -> None:
    with pytest.raises(AssertionError, match="exact"):
        seconds_of(duration=0.25, tempo_bpm=93)  # type: ignore[arg-type]
