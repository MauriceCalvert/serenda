"""Tests for the R014 relaxation-order guard (#0001, v1_4 M2)."""
from __future__ import annotations

import pytest

from subject_generator.relaxation import (
    SG_PENALTY_TIERS,
    assert_r014_ordering,
    load_relaxation_tiers,
)
from subject_generator.sg_constants import _TUNABLES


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
    def check_softened_hard_class_rejected(self) -> None:
        bad: dict = dict(_TUNABLES)
        bad["parallel_fifth_penalty"] = 10
        with pytest.raises(AssertionError, match="never-relax"):
            assert_r014_ordering(tunables=bad)

    def check_negative_penalty_rejected(self) -> None:
        bad: dict = dict(_TUNABLES)
        bad["oscillation_penalty"] = -5
        with pytest.raises(AssertionError, match="non-negative"):
            assert_r014_ordering(tunables=bad)

    def check_missing_mapped_knob_rejected(self) -> None:
        bad: dict = dict(_TUNABLES)
        del bad["oscillation_penalty"]
        with pytest.raises(AssertionError, match="no such key"):
            assert_r014_ordering(tunables=bad)
