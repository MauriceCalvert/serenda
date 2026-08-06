"""How long the close is: a free per-piece draw, conditioned on nothing (S5.3).

Empirical quantiles, not a fitted curve (R4b): p10 = 1 and **62.4%** of the mass sitting at
1 mean a Beta or a copula is wrong at the low end. The retired 752-movement population put
that at 42% (`close_statistics`); re-based on 433 it is stronger, and the one-bar departure
is the ORDINARY case rather than the low tail.
"""
from dataclasses import dataclass

from axis_draw.axis_streams import axis_rng
from close.close_shape import CloseShape
from common.constants import CLOSE_LEAD_IN_BARS, CLOSE_LENGTH_MAX, SEED_AXIS_CLOSE_LENGTH_SALT


@dataclass(frozen=True)
class ClosePlan:
    """How long the close is, in three parts. All in whole bars."""

    bars:         int      # the drawn non-tonic DEPARTURE (S5.2); 1 .. CLOSE_LENGTH_MAX
    lead_in_bars: int      # always CLOSE_LEAD_IN_BARS; a field so the parts travel together

    def __post_init__(self) -> None:
        assert 1 <= self.bars <= CLOSE_LENGTH_MAX, (
            f"close departure is {self.bars} bars, outside 1..{CLOSE_LENGTH_MAX}")
        assert self.lead_in_bars == CLOSE_LEAD_IN_BARS, (
            f"close lead-in is {self.lead_in_bars}, not {CLOSE_LEAD_IN_BARS}")

    @property
    def span_bars(self) -> int:
        """Every bar the close engine appends: lead-in + departure + the resolution bar.

        THE one place this arithmetic is written. S4.3, S4.7, S5.9 and S13 all read it here
        rather than recomputing it, so the total cannot disagree with the appended range.
        """
        return self.lead_in_bars + self.bars + 1


def inverse_cdf(*, cdf: tuple[tuple[int, float], ...], u: float) -> int:
    """The smallest value whose cumulative mass is at least *u*.

    Linear scan over the ascending (value, cumulative) pairs; the caller has already
    validated that the last cumulative is 1, so the loop always returns.
    """
    assert 0.0 <= u < 1.0, f"u must be in [0, 1), got {u}"
    for value, cumulative in cdf:
        if u < cumulative:
            return value
    assert False, f"cdf does not reach u={u}; its last cumulative is {cdf[-1][1]}"


def plan_close_length(*, seed: int, shape: CloseShape) -> ClosePlan:
    """The piece's close length, drawn from the corpus-wide empirical CDF.

    `random.Random.random` returns [0.0, 1.0), which is why `inverse_cdf` compares with
    `<` and not `<=`. The bound on the result is `ClosePlan.__post_init__`, so it cannot
    be bypassed by another construction site.
    """
    rng = axis_rng(seed=seed, salt=SEED_AXIS_CLOSE_LENGTH_SALT)
    return ClosePlan(bars=inverse_cdf(cdf=shape.length_cdf, u=rng.random()),
                     lead_in_bars=CLOSE_LEAD_IN_BARS)
