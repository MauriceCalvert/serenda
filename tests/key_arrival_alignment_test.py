"""#0468: a key arrival lands on a bar a development entry actually starts on.

The alignment snapped arrivals onto `range(dev_start, recap, period)`, a grid the entry loop does not walk. It holds
starts whose statement cannot end by the recap, and it misses the start the loop abuts onto the recap. A 2-bar
invention (C/1000) returned home at bar 29, where no statement fits before the recap at 30. The episode then sounded
D minor's B-flat in C major's bar-29 slots (unwarranted_chromatic x2). The woven sinfonia C/1000 had the 1-bar
variant: home at 25, while the entry loop abutted its last start to 26.
"""
from __future__ import annotations

from fractions import Fraction

from common.testing.dto_builders import a_cadence_spec, a_pair
from planner.entry_planner_alignment import align_journey_to_entries
from planner.entry_planner_grid import development_starts

_H: Fraction = Fraction(1, 2)


def check_a_start_holds_a_whole_statement_before_the_recap() -> None:
    starts: list[int] = development_starts(recap=30, voice_count=2, entry_bars=2)
    assert starts == [5, 9, 13, 17, 21, 25], starts
    assert all(s + 2 <= 30 for s in starts)
    assert 29 in range(5, 30, 4), "precondition: the old grid offered bar 29, where no 2-bar statement fits"


def check_the_last_start_abuts_the_recap_as_the_entry_loop_places_it() -> None:
    starts: list[int] = development_starts(recap=27, voice_count=3, entry_bars=1)
    assert starts[-1] == 26, starts
    assert 25 in range(4, 27, 3), "precondition: the old grid offered bar 25, which the entry loop moves to 26"


def check_the_home_return_of_a_two_bar_invention_lands_on_an_entry() -> None:
    """The C/1000 plan: final cadence resolving at bar 35 over 2 bars puts the recap at bar 30. The proportional home
    return at 28 was snapped to 29; it now lands on the recap, and every arrival starts a statement that fits."""
    pair = a_pair(subject_durations=[_H, _H, _H, _H])
    aligned = align_journey_to_entries(
        key_journey=[(1, "C"), (12, "G"), (21, "Dm"), (28, "C")], pair=pair, voice_count=2,
        cadences=[a_cadence_spec(bar=35, bars=2)])
    assert aligned == [(1, "C"), (13, "G"), (21, "Dm"), (30, "C")], aligned
