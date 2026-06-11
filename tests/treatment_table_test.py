"""Tests for the treatments.yaml loader (v1_4 M7, OD-6)."""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.treatment_table import (
    fragment_follower_delay,
    fragment_head_size,
    load_treatment,
    pedal_type,
)


class CheckTreatmentTable:
    def check_default_inheritance(self) -> None:
        t: dict = load_treatment(name="fragmentation")
        # Own keys override; unspecified keys come from _default.
        assert t["soprano_transform"] == "head"
        assert t["soprano_source"] == "subject"
        assert t["interdictions"] == []

    def check_live_values_match_the_retired_literals(self) -> None:
        # The wire must reproduce the values the renderers hardcoded
        # (byte-identity of the pipeline is the acceptance gate).
        assert fragment_head_size() == 4
        assert fragment_follower_delay() == Fraction(1, 8)
        assert pedal_type(name="pedal_dominant") == "dominant"
        assert pedal_type(name="pedal_tonic") == "tonic"

    def check_unknown_treatment_rejected(self) -> None:
        with pytest.raises(AssertionError, match="unknown treatment"):
            load_treatment(name="no_such_treatment")

    def check_default_is_not_a_treatment(self) -> None:
        with pytest.raises(AssertionError, match="unknown treatment"):
            load_treatment(name="_default")

    def check_non_pedal_treatment_rejected_as_pedal(self) -> None:
        with pytest.raises(AssertionError, match="pedal_type"):
            pedal_type(name="statement")
