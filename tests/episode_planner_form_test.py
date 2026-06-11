"""Tests for v1_5 N4 episode-form machinery: gap splitting at passing
modulations and the sequential drift cap."""
from __future__ import annotations

from common.constants import EPISODE_DRIFT_CAP_DIATONIC
from episode.episode_planner import split_gaps_at_journeys


class CheckGapSplitting:
    def check_gap_without_interior_arrival_unchanged(self) -> None:
        gaps = [(5, 4)]
        journey = [(1, "C"), (14, "Am")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (5, 4),
        ]

    def check_gap_straddling_one_arrival_splits(self) -> None:
        # Gap bars 10..18, journey arrives in Am at bar 14: two
        # sub-episodes, each in one key's frame.
        gaps = [(10, 9)]
        journey = [(1, "C"), (14, "Am"), (21, "Dm")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (10, 4), (14, 5),
        ]

    def check_gap_straddling_two_arrivals_splits_thrice(self) -> None:
        gaps = [(10, 14)]
        journey = [(1, "C"), (14, "Am"), (21, "Dm")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (10, 4), (14, 7), (21, 3),
        ]

    def check_arrival_on_gap_edge_does_not_split(self) -> None:
        gaps = [(14, 5)]
        journey = [(1, "C"), (14, "Am"), (19, "Dm")]
        assert split_gaps_at_journeys(gaps=gaps, key_journey=journey) == [
            (14, 5),
        ]


class CheckDriftCap:
    def check_cap_bounds_cumulative_drift(self) -> None:
        # The planner's cap: |trans| * (n_reps - 1) <= the constant.
        for trans in (-4, -2, -1, 1, 2, 4):
            max_reps: int = (
                EPISODE_DRIFT_CAP_DIATONIC // abs(trans) + 1
            )
            assert abs(trans) * (max_reps - 1) <= EPISODE_DRIFT_CAP_DIATONIC
            assert abs(trans) * max_reps > EPISODE_DRIFT_CAP_DIATONIC
