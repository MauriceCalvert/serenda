"""Falsifiable checks for the one beat model (`theory.metre_beats`), which W4's checker walk and the
seats that price beat octaves both read.

A beat is the metre's NOTATED beat (`theory.metre.beat_length`, #0476): the denominator unit of a
simple metre -- 3/8 included, three eighth beats -- and the dotted group of a compound one. Every
fixture below is authored from that definition, never taken from composed output (E008).

REJECT halves: `is_beat_onset` must refuse a sub-beat onset in each family (an eighth of 6/8, a
sixteenth of 4/4, a quarter of 12/8) -- a predicate that read every denominator unit as a beat, or
every onset as one, fails them. The onset lists fail a grid stepped by the denominator in a
compound metre, or by a dotted group in 3/8.

The beat's first SUBDIVISION (`subdivision_length`) is half a simple beat and a third of a compound
one, written out by hand per metre below: a halving read everywhere fails 6/8, 9/8 and 12/8, a
third read everywhere fails the simple metres, and a 3/8 read as compound fails 3/8. The general
grid (`grid_onsets_in_range`) must REFUSE a step that does not tile the bar -- a quarter in 3/8
would drift off the bar lines it is phased on.
"""
from fractions import Fraction

import pytest

from theory.metre_beats import (
    beat_onsets_in_range,
    grid_onsets_in_range,
    is_beat_onset,
    next_strong_beat_onset,
    subdivision_length,
)

# One bar of each composable metre, and the beat onsets it holds, written out by hand.
_ONE_BAR: dict[tuple[int, int], list[Fraction]] = {
    (4, 4): [Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)],
    (3, 4): [Fraction(0), Fraction(1, 4), Fraction(1, 2)],
    (2, 4): [Fraction(0), Fraction(1, 4)],
    (2, 2): [Fraction(0), Fraction(1, 2)],
    (3, 8): [Fraction(0), Fraction(1, 8), Fraction(1, 4)],
    (6, 8): [Fraction(0), Fraction(3, 8)],
    (9, 8): [Fraction(0), Fraction(3, 8), Fraction(3, 4)],
    (12, 8): [Fraction(0), Fraction(3, 8), Fraction(3, 4), Fraction(9, 8)],
}


def check_is_beat_onset_refuses_a_sub_beat() -> None:
    assert not is_beat_onset(onset=Fraction(1, 8), metre=(6, 8)), "an eighth of 6/8 is inside the dotted beat"
    assert not is_beat_onset(onset=Fraction(1, 16), metre=(4, 4)), "a sixteenth of 4/4 is not a beat"
    assert not is_beat_onset(onset=Fraction(1, 4), metre=(12, 8)), "a quarter of 12/8 is inside the dotted beat"


def check_is_beat_onset_accepts_the_beat() -> None:
    assert is_beat_onset(onset=Fraction(3, 8), metre=(6, 8)), "6/8's second dotted beat"
    assert is_beat_onset(onset=Fraction(1, 8), metre=(3, 8)), "3/8 is simple triple: its second eighth is a beat"
    assert is_beat_onset(onset=Fraction(1, 2), metre=(2, 2)), "2/2's second minim"


def check_a_later_bar_is_read_on_the_piece_s_beats() -> None:
    """An absolute onset: bar 3 of 6/8 starts at 3/4, and its second beat is 3/4 + 3/8."""
    assert is_beat_onset(onset=Fraction(9, 8), metre=(6, 8))
    assert not is_beat_onset(onset=Fraction(7, 8), metre=(6, 8))


def check_one_bar_holds_exactly_its_authored_beats() -> None:
    for metre, beats in _ONE_BAR.items():
        got: list[Fraction] = beat_onsets_in_range(
            start=Fraction(0), end=Fraction(metre[0], metre[1]), metre=metre)
        assert got == beats, f"{metre[0]}/{metre[1]}: {got} != {beats}"


def check_the_predicate_and_the_grid_name_the_same_beats() -> None:
    """The two readings of the one model agree on every 1/48 of two bars: an onset is a beat
    exactly when the grid yields it."""
    for metre in _ONE_BAR:
        end: Fraction = Fraction(2 * metre[0], metre[1])
        grid: set[Fraction] = set(beat_onsets_in_range(start=Fraction(0), end=end, metre=metre))
        for tick in range(int(end * 48)):
            t: Fraction = Fraction(tick, 48)
            assert is_beat_onset(onset=t, metre=metre) == (t in grid), f"{metre}: {t}"


def check_next_strong_beat_is_the_next_accent_strictly_after() -> None:
    """The bound a suspension must resolve before (W7). Strictly AFTER: from an accent the
    answer is the following one, never itself. It reads `is_strong_beat_onset`, so a 3/4 bar has
    one accent (beats 2 and 3 are weak) and a 6/8 bar two, on its dotted beats."""
    f = Fraction
    assert next_strong_beat_onset(f(0), (4, 4)) == f(1, 2)
    assert next_strong_beat_onset(f(1, 2), (4, 4)) == f(1)
    assert next_strong_beat_onset(f(3, 8), (4, 4)) == f(1, 2)
    assert next_strong_beat_onset(f(0), (3, 4)) == f(3, 4), "3/4 is accented on its downbeat only"
    assert next_strong_beat_onset(f(1, 4), (3, 4)) == f(3, 4)
    assert next_strong_beat_onset(f(0), (6, 8)) == f(3, 8)
    assert next_strong_beat_onset(f(1, 16), (6, 8)) == f(3, 8)


# The first subdivision of each metre's beat, written out by hand.
_SUBDIVISION: dict[tuple[int, int], Fraction] = {
    (4, 4): Fraction(1, 8),
    (3, 4): Fraction(1, 8),
    (3, 8): Fraction(1, 16),
    (2, 2): Fraction(1, 4),
    (6, 8): Fraction(1, 8),
    (9, 8): Fraction(1, 8),
    (12, 8): Fraction(1, 8),
}


def check_subdivision_length_is_half_a_simple_beat_and_a_third_of_a_compound_one() -> None:
    for metre, sub in _SUBDIVISION.items():
        assert subdivision_length(metre=metre) == sub, f"{metre[0]}/{metre[1]}"


def check_the_subdivision_grid_of_one_bar() -> None:
    """3/8's six sixteenths and 6/8's six eighths, phased on the bar line."""
    got38: list[Fraction] = grid_onsets_in_range(
        start=Fraction(0), end=Fraction(3, 8), metre=(3, 8), step=subdivision_length(metre=(3, 8)))
    assert got38 == [Fraction(k, 16) for k in range(6)]
    got68: list[Fraction] = grid_onsets_in_range(
        start=Fraction(1, 16), end=Fraction(3, 4), metre=(6, 8), step=subdivision_length(metre=(6, 8)))
    assert got68 == [Fraction(k, 8) for k in range(1, 6)], "phased on the bar line, not on start"


def check_the_beat_grid_is_the_general_grid_stepped_by_the_beat() -> None:
    for metre, beats in _ONE_BAR.items():
        end: Fraction = Fraction(metre[0], metre[1])
        assert grid_onsets_in_range(start=Fraction(0), end=end, metre=metre,
                                    step=beats[1] - beats[0]) == beats


def check_a_step_that_does_not_tile_the_bar_is_refused() -> None:
    with pytest.raises(AssertionError, match="does not tile"):
        grid_onsets_in_range(start=Fraction(0), end=Fraction(3, 8), metre=(3, 8), step=Fraction(1, 4))


def check_a_start_before_the_downbeat_is_phased_on_the_bar_line_before_it() -> None:
    """Reject fixture: the first bar line at or before a NEGATIVE start is a floor. A truncation
    toward zero starts the walk at 0 and silently drops the beat at -1/4 inside the range."""
    assert grid_onsets_in_range(start=Fraction(-3, 8), end=Fraction(1, 2), metre=(4, 4),
                                step=Fraction(1, 4)) == [Fraction(-1, 4), Fraction(0), Fraction(1, 4)]
