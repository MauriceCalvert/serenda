"""Tests for the R014 relaxation-order guard (#0001, v1_4 M2)."""
from __future__ import annotations

import pytest

from theory.relaxation import (
    SG_PENALTY_TIERS,
    assert_knob_invariants,
    assert_r014_ordering,
    load_relaxation_tiers,
)
from theory.sg_constants import _TUNABLES


class CheckRelaxationTiers:
    def check_live_file_matches_r014(self) -> None:
        tiers: dict[str, int] = load_relaxation_tiers()
        assert tiers["RANGE"] == 1
        assert tiers["voice_overlap"] == 2
        assert tiers["parallel_fifth"] == 3
        assert tiers["CROSS_RELATION"] == 4
        assert tiers["pitch_repetition"] == 5
        assert tiers["leap_augmented"] == 6
        assert tiers["consecutive_leaps_same_direction"] == 7
        assert tiers["leap_not_compensated"] == 8

    def check_live_tunables_pass(self) -> None:
        assert_r014_ordering(tunables=_TUNABLES)

    def check_mapped_knobs_exist(self) -> None:
        for knob in SG_PENALTY_TIERS:
            assert knob in _TUNABLES, f"{knob} mapped but not a tunable"


class CheckOrderingGuardRejects:
    # The live SG_PENALTY_TIERS is empty since #0005 deleted
    # oscillation_penalty (a hard ban, not a soft weight). The reject
    # paths are exercised with synthetic penalty-tier maps so the guard
    # stays falsifiable independent of any live knob. pitch_repetition is
    # tier 5 and leap_augmented tier 6 in relaxation_order.yaml.

    def check_softened_hard_class_rejected(self) -> None:
        # This branch scans tunable NAMES, independent of the tier map.
        bad: dict = dict(_TUNABLES)
        bad["parallel_fifth_penalty"] = 10
        with pytest.raises(AssertionError, match="never-relax"):
            assert_r014_ordering(tunables=bad)

    def check_negative_penalty_rejected(self) -> None:
        synthetic: dict = {"neg_knob": ("pitch_repetition", 5)}
        with pytest.raises(AssertionError, match="non-negative"):
            assert_r014_ordering(
                tunables={"neg_knob": -5}, penalty_tiers=synthetic,
            )

    def check_missing_mapped_knob_rejected(self) -> None:
        synthetic: dict = {"ghost_knob": ("pitch_repetition", 5)}
        with pytest.raises(AssertionError, match="no such key"):
            assert_r014_ordering(tunables={}, penalty_tiers=synthetic)

    def check_cross_tier_magnitude_inversion_rejected(self) -> None:
        # tier-5 (more severe) knob outweighed by a tier-6 knob.
        synthetic: dict = {
            "t5_knob": ("pitch_repetition", 5),
            "t6_knob": ("leap_augmented", 6),
        }
        with pytest.raises(AssertionError, match="R014 ordering violated"):
            assert_r014_ordering(
                tunables={"t5_knob": 10, "t6_knob": 20},
                penalty_tiers=synthetic,
            )

    def check_wrong_tier_mapping_rejected(self) -> None:
        # Knob claims tier 6 for a class relaxation_order.yaml puts at 5.
        synthetic: dict = {"x_knob": ("pitch_repetition", 6)}
        with pytest.raises(AssertionError, match="relaxation_order.yaml says"):
            assert_r014_ordering(
                tunables={"x_knob": 5}, penalty_tiers=synthetic,
            )


class CheckKnobInvariants:
    """The knob-diet cross-knob guard (2026-07-21): a soft limit must sit
    below its hard cap, or the survivor is silently switched off. Each reject
    doctors the live tunables to violate exactly one invariant (falsifiable)."""

    def check_live_tunables_pass(self) -> None:
        assert_knob_invariants(tunables=_TUNABLES)

    def check_span_soft_limit_at_hard_cap_rejected(self) -> None:
        # span_soft_limit == subject_max_span_diatonic -> excess ceiling 0.
        bad: dict = dict(_TUNABLES)
        bad["span_soft_limit"] = bad["subject_max_span_diatonic"]
        with pytest.raises(AssertionError, match="span_soft_limit"):
            assert_knob_invariants(tunables=bad)

    def check_line_span_target_at_ceiling_rejected(self) -> None:
        # line_span_soft_target == line_span_safety_ceiling -> cost never bites.
        bad: dict = dict(_TUNABLES)
        bad["line_span_soft_target"] = bad["line_span_safety_ceiling"]
        with pytest.raises(AssertionError, match="line_span_soft_target"):
            assert_knob_invariants(tunables=bad)

    def check_kopfmotiv_span_below_leap_floor_rejected(self) -> None:
        # kopfmotiv_span_fugue < km_leap_floor_diatonic -> empty enumerated pool.
        bad: dict = dict(_TUNABLES)
        bad["kopfmotiv_span_fugue"] = bad["km_leap_floor_diatonic"] - 1
        with pytest.raises(AssertionError, match="kopfmotiv_span_fugue"):
            assert_knob_invariants(tunables=bad)
