"""Veto or cost (checker.fault_cost; operator ruling 2026-10-07, CLAUDE.md S Out of the rut): the checker's own
per-fault verdict for check_piece's faults, the kind for a raw predicate's, and a cadence-scoped kind refused there."""
from __future__ import annotations

from fractions import Fraction

import pytest

from checker.fault_cost import cost, hard, is_hard_kind
from checker.piece_checker_faults import PieceFault


def _fault(kind: str, severity: str) -> PieceFault:
    return PieceFault(kind=kind, onset=Fraction(0), voices=(0, 1), detail="", severity=severity)


def check_check_piece_faults_are_read_by_their_assigned_severity() -> None:
    faults = [_fault("parallel_perfect", "warning"), _fault("beat_octaves", "warning"), _fault("range", "error"),
              _fault("exposed_second_over_sustain", "error"), _fault("exposed_second_over_sustain", "warning")]
    assert cost(faults) == 3
    assert [f.kind for f in hard(faults)] == ["range", "exposed_second_over_sustain"], (
        "a cadence-scoped kind is hard only where the checker said so (inside a cadence window)")


def check_raw_predicate_faults_are_read_by_kind() -> None:
    assert is_hard_kind("range") and is_hard_kind("literal_repeat")
    assert not is_hard_kind("parallel_perfect") and not is_hard_kind("metric_parallels")
    assert not is_hard_kind("voice_crossing") and not is_hard_kind("hand_reach")


def check_a_cadence_scoped_kind_has_no_kind_level_verdict() -> None:
    with pytest.raises(AssertionError, match="cadence-scoped"):
        is_hard_kind("masked_resolution")
