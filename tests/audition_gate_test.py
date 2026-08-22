"""E010 audition gate: a piece with errors is not fit for audition.

Four per E004. Technical: a warning-only fault list passes, an error-severity
fault list raises (the E007 reject fixture -- the gate must refuse it). Musical:
a clean (empty) fault list passes, and a real musical defect (a parallel fifth,
severity error) is refused with its kind/bar in the message.
"""

from fractions import Fraction

# Imported by NAME is safe: neither gate function starts with `check_`, so pytest
# does not try to collect them as tests (unlike the piece_checker functions).
from checker.audition_gate import assert_audition_clean, error_faults
from checker.piece_checker_faults import PieceFault

_f = Fraction


def _fault(kind: str, severity: str) -> PieceFault:
    return PieceFault(
        kind=kind, onset=_f(7), voices=(0, 1),
        detail=f"{kind} for the fixture", severity=severity,
    )


def check_warning_only_passes() -> None:
    """Positive technical: warnings do not gate the audition (D012)."""
    faults: list[PieceFault] = [_fault("cross_bar_repeat", "warning")]
    assert_audition_clean(faults=faults, context="fixture")   # must not raise
    assert error_faults(faults=faults) == []


def check_error_fault_is_refused() -> None:
    """Negative technical (E007 reject fixture): one error refuses the audition."""
    faults: list[PieceFault] = [_fault("chord_not_stated", "error")]
    try:                                     # lawcheck: L001 assert-raises is the SUT
        assert_audition_clean(faults=faults, context="fixture")
    except AssertionError as exc:
        assert "E010" in str(exc) and "chord_not_stated" in str(exc)
        return
    raise AssertionError("an error-carrying piece was not refused for audition")


def check_clean_piece_passes() -> None:
    """Positive musical: a piece the checker reports nothing on is fit."""
    assert_audition_clean(faults=[], context="fixture")   # must not raise


def check_parallel_fifth_is_refused() -> None:
    """Negative musical: a real defect (a parallel fifth) is refused, named."""
    faults: list[PieceFault] = [
        _fault("cross_bar_repeat", "warning"),
        _fault("parallel_fifth", "error"),
    ]
    errors: list[PieceFault] = error_faults(faults=faults)
    assert len(errors) == 1 and errors[0].kind == "parallel_fifth"
    try:                                     # lawcheck: L001 assert-raises is the SUT
        assert_audition_clean(faults=faults, context="prelude_C_1000")
    except AssertionError as exc:
        assert "parallel_fifth" in str(exc) and "prelude_C_1000" in str(exc)
        return
    raise AssertionError("a parallel-fifth piece was not refused for audition")
