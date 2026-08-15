"""The planned harmonic journey's structural invariants (harmonic_journey_spine.md).

Falsifiable: a valid I -> V -> I journey passes; a gap between phases, a start off bar 1,
or an endpoint that is not the home tonic must each raise.
"""

import pytest

from planner.journey_plan import (
    HarmonicGoal,
    HarmonicJourney,
    Phase,
    as_key_journey,
    validate_journey,
)


def _goal(degree: int, key: str = "C", tonicises: bool = False) -> HarmonicGoal:
    return HarmonicGoal(degree=degree, key=key, tonicises=tonicises)


def _valid_journey() -> HarmonicJourney:
    # I (bars 1-8) -> V area (9-14) -> I (15-20): opens and closes home, contiguous.
    return HarmonicJourney(home_key="C", phases=(
        Phase(_goal(1, "C"), start_bar=1, bars=8),
        Phase(_goal(5, "G", tonicises=True), start_bar=9, bars=6),
        Phase(_goal(1, "C"), start_bar=15, bars=6),
    ))


def check_valid_journey_passes_and_measures() -> None:
    j = _valid_journey()
    validate_journey(j)                       # does not raise
    assert j.total_bars == 20
    assert j.phases[1].end_bar == 14


def check_gap_between_phases_is_rejected() -> None:
    j = HarmonicJourney(home_key="C", phases=(
        Phase(_goal(1, "C"), start_bar=1, bars=8),
        Phase(_goal(1, "C"), start_bar=10, bars=6),   # gap: bar 9 uncovered
    ))
    with pytest.raises(AssertionError, match="tile contiguously"):
        validate_journey(j)


def check_overlap_between_phases_is_rejected() -> None:
    j = HarmonicJourney(home_key="C", phases=(
        Phase(_goal(1, "C"), start_bar=1, bars=8),
        Phase(_goal(1, "C"), start_bar=8, bars=6),    # overlap: bar 8 shared
    ))
    with pytest.raises(AssertionError, match="tile contiguously"):
        validate_journey(j)


def check_must_open_at_bar_one() -> None:
    j = HarmonicJourney(home_key="C", phases=(
        Phase(_goal(1, "C"), start_bar=2, bars=8),
        Phase(_goal(1, "C"), start_bar=10, bars=6),
    ))
    with pytest.raises(AssertionError, match="open at bar 1"):
        validate_journey(j)


def check_must_open_on_home_tonic() -> None:
    j = HarmonicJourney(home_key="C", phases=(
        Phase(_goal(5, "C"), start_bar=1, bars=8),    # opens on V, not I
        Phase(_goal(1, "C"), start_bar=9, bars=6),
    ))
    with pytest.raises(AssertionError, match="open on the home tonic"):
        validate_journey(j)


def check_must_close_on_home_tonic() -> None:
    j = HarmonicJourney(home_key="C", phases=(
        Phase(_goal(1, "C"), start_bar=1, bars=8),
        Phase(_goal(5, "G", tonicises=True), start_bar=9, bars=6),  # closes on a foreign area
    ))
    with pytest.raises(AssertionError, match="close on the home tonic"):
        validate_journey(j)


def check_empty_journey_is_rejected() -> None:
    with pytest.raises(AssertionError, match="at least one phase"):
        validate_journey(HarmonicJourney(home_key="C", phases=()))


def check_goal_degree_out_of_range_is_rejected() -> None:
    with pytest.raises(AssertionError, match="diatonic station"):
        HarmonicGoal(degree=8, key="C", tonicises=False)


def check_phase_zero_bars_is_rejected() -> None:
    with pytest.raises(AssertionError, match="span >= 1 bar"):
        Phase(_goal(1, "C"), start_bar=1, bars=0)


def check_as_key_journey_lists_arrivals() -> None:
    # I (1-8) -> G area (9-14) -> I (15-20): three key arrivals at their start bars.
    assert as_key_journey(_valid_journey()) == [(1, "C"), (9, "G"), (15, "C")]


def check_as_key_journey_coalesces_consecutive_home_phases() -> None:
    # a functional dominant station stays in C, so it is NOT a new key arrival.
    j = HarmonicJourney(home_key="C", phases=(
        Phase(_goal(1, "C"), start_bar=1, bars=4),
        Phase(_goal(5, "C"), start_bar=5, bars=4),                    # functional V, still C
        Phase(_goal(5, "G", tonicises=True), start_bar=9, bars=4),
        Phase(_goal(1, "C"), start_bar=13, bars=4),
    ))
    assert as_key_journey(j) == [(1, "C"), (9, "G"), (13, "C")]


def check_as_key_journey_starts_at_bar_one() -> None:
    aj = as_key_journey(_valid_journey())
    assert aj[0] == (1, "C")
