"""Falsifiable checks for the four journey stations (`analysis.form.journey_stations`).

The pinned case is BWV 804's key-area path as the corpus states it, because a station is
only useful if two readers agree on it: the exposition ends where the music first leaves
home, the far point is the area farthest round the circle of fifths (ties to the LATER
area, as `climax_placement` ties), and the return is the LAST home area -- which must not
also be the first, or a single-key movement would report a return it never left home to make.
"""
from __future__ import annotations

import pytest

from analysis.form.journey_stations import (areas_from_rows, far_point_area, station_at)

# BWV 804 (Duetto III in G), every tKeyArea row in bar order.
_BWV_804: list[tuple[int, int, str]] = [
    (1, 10, "G major"), (11, 17, "E minor"), (18, 21, "B minor"), (22, 22, "G major"),
    (23, 25, "C major"), (26, 27, "A minor"), (28, 39, "G major"),
]


def check_the_far_point_is_the_farthest_area_round_the_fifths() -> None:
    areas = areas_from_rows(rows=_BWV_804)
    far = far_point_area(areas=areas)
    assert (far.bar_lo, far.bar_hi, far.distance) == (18, 21, 4)


def check_the_four_stations_of_a_stated_journey() -> None:
    areas = areas_from_rows(rows=_BWV_804)
    assert [station_at(areas=areas, bar=bar) for bar in (1, 10, 12, 19, 24, 30, 39)] == [
        "exposition", "exposition", "middle", "far_point", "middle", "return", "return"]


def check_a_tie_on_distance_goes_to_the_later_area() -> None:
    rows = [(1, 4, "C major"), (5, 8, "F# major"), (9, 12, "C major"),
            (13, 16, "F# minor")]
    areas = areas_from_rows(rows=rows)
    assert far_point_area(areas=areas).bar_lo == 13


def check_a_single_key_movement_is_exposition_throughout_and_never_returns() -> None:
    """Nothing left home, so there is nothing to come back to."""
    areas = areas_from_rows(rows=[(1, 8, "C major"), (9, 16, "C major")])
    assert {station_at(areas=areas, bar=bar) for bar in (1, 9, 16)} == {"exposition"}


def check_the_home_is_the_first_row_whatever_its_method() -> None:
    """`anchor_home` relabels the opening area, so the first row carries the home."""
    areas = areas_from_rows(rows=[(1, 4, "E minor"), (5, 8, "B minor"), (9, 12, "E minor")])
    assert areas[0].distance == 0 and areas[1].distance == 1
    assert station_at(areas=areas, bar=10) == "return"


def check_a_bar_outside_every_area_is_refused() -> None:
    areas = areas_from_rows(rows=_BWV_804)
    with pytest.raises(AssertionError) as caught:
        station_at(areas=areas, bar=99)
    assert "outside every key area" in str(caught.value)


def check_overlapping_or_unsorted_areas_are_refused() -> None:
    with pytest.raises(AssertionError):
        areas_from_rows(rows=[(1, 10, "C major"), (8, 12, "G major")])
    with pytest.raises(AssertionError):
        areas_from_rows(rows=[(11, 20, "C major"), (1, 10, "G major")])
    with pytest.raises(AssertionError):
        areas_from_rows(rows=[(10, 4, "C major")])


def check_an_empty_row_set_is_refused() -> None:
    with pytest.raises(AssertionError):
        areas_from_rows(rows=[])
