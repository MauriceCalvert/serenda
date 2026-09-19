"""Falsifiable checks for the beat-vertical census (`analysis.harmony.beat_verticals`).

The census has to be right about three things or W4's ceiling is a fiction. An OPEN beat --
either voice silent -- is neither an octave nor a not-octave and must stay out of the
denominator, or a resting piece reads as consonant. A HELD pair (neither voice moved) is one
sonority, not two, and must not be counted as a beat-to-beat octave. And a share with a zero
denominator is `None`, never `0.0`: a piece with no sounding beat has no octave share, and a
zero there would drag a pooled ceiling down.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.harmony.beat_verticals import BeatVertical, census, shares, verticals

_GRID: tuple[Fraction, ...] = tuple(Fraction(n, 4) for n in range(4))
_DOWNBEATS = frozenset({Fraction(0)})


def _v(t: Fraction, hi: "int | None", lo: "int | None",
       polyphonic: bool = False) -> BeatVertical:
    return BeatVertical(t=t, hi=hi, lo=lo, polyphonic=polyphonic)


def check_an_interval_class_is_the_octave_reduced_distance() -> None:
    assert _v(Fraction(0), 72, 60).interval_class == 0
    assert _v(Fraction(0), 67, 60).interval_class == 7
    assert _v(Fraction(0), 72, None).interval_class is None
    assert _v(Fraction(0), 72, None).open


def check_verticals_sample_both_voices_on_the_grid() -> None:
    upper = [(Fraction(0), Fraction(1, 2), 72)]
    lower = [(Fraction(0), Fraction(1), 60)]
    got = verticals(upper=upper, lower=lower, grid=_GRID)
    assert [(v.hi, v.lo) for v in got] == [(72, 60), (72, 60), (None, 60), (None, 60)]


def check_verticals_refuse_a_grid_that_does_not_start_at_the_downbeat() -> None:
    with pytest.raises(AssertionError):
        verticals(upper=[], lower=[], grid=(Fraction(1, 4),))


def check_an_open_beat_leaves_the_denominator() -> None:
    verts = (_v(Fraction(0), 72, 60), _v(Fraction(1, 4), None, 60),
             _v(Fraction(1, 2), 67, 60))
    row = census(verts=verts, downbeats=_DOWNBEATS)
    assert (row.beats, row.open_beats, row.octave_beats) == (3, 1, 1)
    assert shares(row)["octave_share"] == 0.5


def check_a_held_octave_is_one_sonority_not_a_beat_to_beat_pair() -> None:
    verts = (_v(Fraction(0), 72, 60), _v(Fraction(1, 4), 72, 60))
    row = census(verts=verts, downbeats=_DOWNBEATS)
    assert row.consecutive_octaves == {"held": 1, "oblique": 0, "similar": 0, "contrary": 0}
    assert shares(row)["consecutive_octave_share"] == 0.0


def check_the_three_moving_classes_are_told_apart() -> None:
    cases = {
        "similar": (74, 62),        # both up
        "contrary": (67, 67),       # upper down, lower up, converging on a unison
        "oblique": (72, 48),        # upper still, lower moves
    }
    for name, (hi, lo) in cases.items():
        verts = (_v(Fraction(0), 72, 60), _v(Fraction(1, 4), hi, lo))
        row = census(verts=verts, downbeats=_DOWNBEATS)
        assert row.consecutive_octaves[name] == 1, name
        assert shares(row)["consecutive_octave_share"] == 1.0


def check_an_open_beat_between_two_octaves_breaks_the_pair() -> None:
    verts = (_v(Fraction(0), 72, 60), _v(Fraction(1, 4), None, 60),
             _v(Fraction(1, 2), 74, 62))
    row = census(verts=verts, downbeats=_DOWNBEATS)
    assert row.consecutive_pairs == 0
    assert row.consecutive_octaves == {"held": 0, "oblique": 0, "similar": 0, "contrary": 0}


def check_downbeat_octaves_are_counted_against_sounding_downbeats_only() -> None:
    verts = (_v(Fraction(0), 72, 60), _v(Fraction(1, 4), 67, 60))
    row = census(verts=verts, downbeats=_DOWNBEATS)
    assert (row.downbeats, row.downbeat_octaves) == (1, 1)
    assert shares(row)["downbeat_octave_share"] == 1.0


def check_a_zero_denominator_gives_null_and_never_a_zero_share() -> None:
    verts = (_v(Fraction(0), None, None),)
    row = census(verts=verts, downbeats=_DOWNBEATS)
    assert shares(row) == {"octave_share": None, "downbeat_octave_share": None,
                           "consecutive_octave_share": None}


def check_a_polyphonic_beat_is_counted_so_the_choice_is_visible() -> None:
    verts = (_v(Fraction(0), 72, 60, polyphonic=True), _v(Fraction(1, 4), 67, 60))
    assert census(verts=verts, downbeats=_DOWNBEATS).polyphonic_beats == 1


def check_a_census_of_nothing_is_refused() -> None:
    with pytest.raises(AssertionError):
        census(verts=(), downbeats=_DOWNBEATS)
