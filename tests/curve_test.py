"""Checks for ControlCurve (perf-render spec 1).

Each validator ships a fixture it must reject (CLAUDE.md Testing): empty
points, non-increasing onsets, an out-of-[0,1] value. The behavioural checks
pin linear interpolation, the flat held tails, and the single-point constant
(the keyboard's one sampled value)."""
from fractions import Fraction

import pytest

from humanisation.curve import Breakpoint, ControlCurve, constant_curve


def _bp(onset: Fraction | int, value: float) -> Breakpoint:
    return Breakpoint(onset=Fraction(onset), value=value)


def check_rejects_empty_points() -> None:
    with pytest.raises(AssertionError):
        ControlCurve(points=())


def check_rejects_equal_onsets() -> None:
    with pytest.raises(AssertionError):
        ControlCurve(points=(_bp(0, 0.2), _bp(0, 0.4)))


def check_rejects_decreasing_onsets() -> None:
    with pytest.raises(AssertionError):
        ControlCurve(points=(_bp(Fraction(1, 2), 0.2), _bp(Fraction(1, 4), 0.4)))


def check_rejects_value_above_one() -> None:
    with pytest.raises(AssertionError):
        ControlCurve(points=(_bp(0, 1.5),))


def check_rejects_value_below_zero() -> None:
    with pytest.raises(AssertionError):
        ControlCurve(points=(_bp(0, -0.1),))


def check_single_point_is_constant() -> None:
    c: ControlCurve = ControlCurve(points=(_bp(Fraction(1, 4), 0.6),))
    assert c.sample(Fraction(0)) == 0.6
    assert c.sample(Fraction(1, 4)) == 0.6
    assert c.sample(Fraction(2)) == 0.6


def check_constant_curve_helper() -> None:
    c: ControlCurve = constant_curve(value=0.42)
    assert c.sample(Fraction(0)) == 0.42
    assert c.sample(Fraction(7, 8)) == 0.42


def check_linear_interpolation_midpoint() -> None:
    c: ControlCurve = ControlCurve(points=(_bp(0, 0.0), _bp(1, 1.0)))
    assert c.sample(Fraction(1, 2)) == pytest.approx(0.5)
    assert c.sample(Fraction(1, 4)) == pytest.approx(0.25)


def check_breakpoint_value_is_exact() -> None:
    # Sampling exactly at a breakpoint returns its value verbatim (the
    # byte-identity anchor: velocity = curve.sample(onset)).
    c: ControlCurve = ControlCurve(
        points=(_bp(0, 0.1), _bp(Fraction(1, 2), 0.8), _bp(1, 0.3)))
    assert c.sample(Fraction(1, 2)) == 0.8


def check_flat_before_first_and_after_last() -> None:
    c: ControlCurve = ControlCurve(
        points=(_bp(Fraction(1, 4), 0.3), _bp(Fraction(3, 4), 0.9)))
    assert c.sample(Fraction(0)) == 0.3   # before the first -> held
    assert c.sample(Fraction(1)) == 0.9   # after the last -> held
