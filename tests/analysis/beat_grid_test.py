"""Falsifiable checks for the shared beat grid and exact-offset read.

The reject that matters is `as_fraction`: the corpus stores a whole-note offset as a float
derived from an exact `Fraction(tick, 4 * ppq)`, so every real value round-trips bit-exactly
on the fine grid. A value that does NOT is a foreign file or a corruption, and snapping it
would be a repair downstream of the fact (D008). There is no epsilon here.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.form.beat_grid import (as_fraction, beat_grid, polyphony_at, sounding_at)

# A quaver line: two notes, then a rest (the second note's duration stops short of the third).
_VOICE: list[tuple[Fraction, Fraction, int]] = [
    (Fraction(0), Fraction(1, 4), 60),
    (Fraction(1, 2), Fraction(1, 4), 64),
]


def check_a_simple_metre_beats_on_its_denominator() -> None:
    assert beat_grid(metre=(4, 4), end=Fraction(1)) == (
        Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4))
    assert beat_grid(metre=(3, 8), end=Fraction(3, 8)) == (
        Fraction(0), Fraction(1, 8), Fraction(1, 4))


def check_a_compound_metre_beats_on_its_dotted_group() -> None:
    """12/8 is four dotted quarters, not twelve eighths."""
    assert beat_grid(metre=(12, 8), end=Fraction(3, 2)) == (
        Fraction(0), Fraction(3, 8), Fraction(3, 4), Fraction(9, 8))


def check_beat_grid_refuses_a_movement_of_no_length() -> None:
    with pytest.raises(AssertionError):
        beat_grid(metre=(4, 4), end=Fraction(0))


def check_sounding_at_is_half_open_on_the_stored_duration() -> None:
    assert sounding_at(rows=_VOICE, t=Fraction(0)) == 60
    assert sounding_at(rows=_VOICE, t=Fraction(1, 8)) == 60
    assert sounding_at(rows=_VOICE, t=Fraction(1, 4)) is None      # the rest
    assert sounding_at(rows=_VOICE, t=Fraction(1, 2)) == 64


def check_a_double_stop_reports_its_top_note_and_is_counted() -> None:
    rows = [(Fraction(0), Fraction(1, 2), 60), (Fraction(0), Fraction(1, 2), 67)]
    assert sounding_at(rows=rows, t=Fraction(0)) == 67
    assert polyphony_at(rows=rows, t=Fraction(0)) == 2
    assert polyphony_at(rows=_VOICE, t=Fraction(0)) == 1


def check_sounding_at_refuses_unsorted_rows() -> None:
    with pytest.raises(AssertionError):
        sounding_at(rows=list(reversed(_VOICE)), t=Fraction(0))


def check_as_fraction_round_trips_every_offset_the_corpus_can_write() -> None:
    """ppq 384 and 480 both divide the fine grid, so their ticks land exactly."""
    for ppq in (384, 480):
        for tick in (0, 1, 7, 383, 480, 1921):
            value = Fraction(tick, 4 * ppq)
            assert as_fraction(float(value)) == value


def check_as_fraction_refuses_an_off_grid_value_rather_than_snapping_it() -> None:
    with pytest.raises(AssertionError) as caught:
        as_fraction(0.1234567)
    assert "Nothing is snapped here" in str(caught.value)
