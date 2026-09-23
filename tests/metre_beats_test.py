"""Falsifiable checks for the one beat model (`theory.metre_beats`), which W4's checker walk and the
seats that price beat octaves both read.

A beat is the metre's NOTATED beat (`theory.metre.beat_length`, #0476): the denominator unit of a
simple metre -- 3/8 included, three eighth beats -- and the dotted group of a compound one. Every
fixture below is authored from that definition, never taken from composed output (E008).

REJECT halves: `is_beat_onset` must refuse a sub-beat onset in each family (an eighth of 6/8, a
sixteenth of 4/4, a quarter of 12/8) -- a predicate that read every denominator unit as a beat, or
every onset as one, fails them. The onset lists fail a grid stepped by the denominator in a
compound metre, or by a dotted group in 3/8.
"""
from fractions import Fraction

from theory.metre_beats import beat_onsets_in_range, is_beat_onset, next_strong_beat_onset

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
