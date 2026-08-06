"""The curve walk (S6.8; fixtures S14.3).

Split from `axis_draw_test.py` for M008 (see that module's docstring).

**A curve is not a probability.** These two measured-parameter fixtures are what would
catch a curve flattened into a per-bar coin.
"""
import random

import pytest

from axis_draw.axis_walk import walk_curve


def _lag(*, xs: tuple[float, ...], k: int) -> float:
    mean = sum(xs) / len(xs)
    var = sum((v - mean) ** 2 for v in xs)
    cov = sum((xs[i] - mean) * (xs[i + k] - mean) for i in range(len(xs) - k))
    return cov / var


def _sd(*, xs: tuple[float, ...]) -> float:
    mean = sum(xs) / len(xs)
    return (sum((v - mean) ** 2 for v in xs) / (len(xs) - 1)) ** 0.5


# ---- the curve walk ---------------------------------------------------------

def check_the_walk_reproduces_the_measured_autocorrelation() -> None:
    """The density curve's own measured parameters: lag-1 +0.18, within-movement sd 4.76.
    Tolerance 0.05 is about 3 standard errors at n=4000."""
    xs = walk_curve(rng=random.Random(1000), centre=18.0, rho=0.18, sd=4.76, n=4000,
                    lo=4.0, hi=48.0)
    assert abs(_lag(xs=xs, k=1) - 0.18) < 0.05, _lag(xs=xs, k=1)
    assert abs(_sd(xs=xs) - 4.76) < 0.3, _sd(xs=xs)


def check_the_walk_is_not_white_noise() -> None:
    """The fixture that would catch a curve flattened into a per-bar coin. The i.i.d.
    null predicts lag-1 -0.018 against a measured +0.439."""
    xs = walk_curve(rng=random.Random(1000), centre=54.0, rho=0.439, sd=3.39, n=4000,
                    lo=30.0, hi=80.0)
    assert _lag(xs=xs, k=1) > 0.35, _lag(xs=xs, k=1)
    assert abs(_lag(xs=xs, k=2) - 0.439 ** 2) < 0.06, _lag(xs=xs, k=2)


def check_the_walk_rejects_a_centre_outside_its_bounds() -> None:
    with pytest.raises(AssertionError):
        walk_curve(rng=random.Random(1), centre=99.0, rho=0.18, sd=4.76, n=8, lo=4.0,
                   hi=48.0)


def check_the_walk_clamps_to_its_mined_bounds() -> None:
    xs = walk_curve(rng=random.Random(7), centre=5.0, rho=0.9, sd=20.0, n=500, lo=4.0,
                    hi=48.0)
    assert min(xs) >= 4.0 and max(xs) <= 48.0, (min(xs), max(xs))


