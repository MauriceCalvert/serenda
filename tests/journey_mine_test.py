"""Pure-core tests for the harmonic-journey mine (`analysis.harmony.journey_mine`).

The core is pure over already-read tuples, so it needs no DB. Every checker ships alongside a
must-REJECT fixture: a closed vocabulary that pools an unknown value silently is worthless.
"""
import pytest

from analysis.harmony.journey_mine import (
    backbone, key_area_itinerary, parse_key, roman, station_itinerary,
    station_proportions,
)


def check_parse_key_splits_on_last_space():
    assert parse_key(key="C major") == (0, "major")
    assert parse_key(key="A# major") == (10, "major")
    assert parse_key(key="F minor") == (5, "minor")


def check_parse_key_rejects_bare_name():
    # No mode word -> not '<root> <mode>'. Must reject, never guess major.
    with pytest.raises(AssertionError):
        parse_key(key="C")


def check_parse_key_rejects_unknown_mode():
    with pytest.raises(AssertionError):
        parse_key(key="C dorian")


def check_roman_is_home_relative_and_cased_by_token_mode():
    # G major is degree 5 of C major -> "V"; A minor is degree 6 -> "vi" (lower by its mode).
    assert roman(root_pc=7, tonic_pc=0, tonic_mode="major", token_mode="major") == "V"
    assert roman(root_pc=9, tonic_pc=0, tonic_mode="major", token_mode="minor") == "vi"
    assert roman(root_pc=0, tonic_pc=0, tonic_mode="major", token_mode="major") == "I"


def check_key_area_itinerary_collapses_and_sums_bars():
    # C(1-4) G(5-5) G(6-7) C(8-9): the two adjacent G areas collapse; bars sum.
    areas = [(1, 4, "C major"), (5, 5, "G major"),
             (6, 7, "G major"), (8, 9, "C major")]
    itin = key_area_itinerary(areas=areas)
    assert itin == [("I", 4), ("V", 3), ("I", 2)]


def check_backbone_drops_interior_tonic_returns():
    itin = [("I", 4), ("V", 1), ("I", 1), ("ii", 2), ("V", 1), ("I", 3)]
    assert backbone(itinerary=itin) == ("I", "V", "ii", "V", "I")


def check_station_itinerary_rle_and_local_degree():
    # tonic,tonic,dominant,tonic -> three runs; dominant opens on root 7 in C = degree 5 = "V".
    rows = [
        (0.0, 1.0, "C major", 0, "tonic"),
        (1.0, 1.0, "C major", 0, "tonic"),
        (2.0, 1.0, "C major", 7, "dominant"),
        (3.0, 1.0, "C major", 0, "tonic"),
    ]
    stations = station_itinerary(rows=rows)
    assert stations == [("tonic", 2.0, "I"), ("dominant", 1.0, "V"), ("tonic", 1.0, "I")]


def check_station_itinerary_rejects_unknown_function():
    rows = [(0.0, 1.0, "C major", 0, "cadence")]      # not in the closed set
    with pytest.raises(AssertionError):
        station_itinerary(rows=rows)


def check_station_proportions_are_time_fractions():
    stations = [("tonic", 3.0, "I"), ("dominant", 1.0, "V")]
    props = station_proportions(stations=stations)
    assert props["tonic"] == pytest.approx(0.75)
    assert props["dominant"] == pytest.approx(0.25)
    # Every station-type present, absent = 0.0.
    assert props["predominant"] == 0.0
    assert props["tonicisation"] == 0.0
    assert props["other"] == 0.0
    assert sum(props.values()) == pytest.approx(1.0)


def check_an_arrival_counts_as_applied_only_with_a_foreign_tone():
    """`journey_approach.arrival_counts`: C -> G through D major (F# foreign to C) is an applied dominant; C -> F
    through C major is the dominant's root but C's own tonic, an oblique pivot (REJECT); a chord inside one key is no
    arrival."""
    from analysis.harmony.journey_approach import arrival_counts
    to_g = [("C major", 0, "major"), ("C major", 2, "major"), ("G major", 7, "major")]
    to_f = [("C major", 0, "major"), ("F major", 5, "major")]
    to_f7 = [("C major", 0, "dom7"), ("F major", 5, "major")]
    away = [("C major", 9, "minor"), ("A minor", 9, "minor")]
    assert arrival_counts(to_g) == (1, 1, 1)
    assert arrival_counts(to_f) == (1, 1, 0)
    assert arrival_counts(to_f7) == (1, 1, 1)          # the seventh, Bb, is foreign to C
    assert arrival_counts(away) == (1, 0, 0)
    assert arrival_counts([("C major", 0, "major")] * 3) == (0, 0, 0)
