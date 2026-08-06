"""The close-length file's own falsifiability gate (S5.3's table).

Every published statistic of the **433-movement** population, asserted against the mined
CDF at load. This is what stops a re-mine against a different population from silently
changing the close: a file that fails any of these is rejected with the statistic, the
expected value and the value found.

**The 752-movement population is RETIRED and must not be reasoned from** (#0283, 2026-08-06):
it was never reproducible, because no selection criterion was recorded for it. The criterion
is now authored in `planner_authority_measurements.md` S2 -- which also records a FIRST
attempt that its own first run refuted, so a reader who reasons from that section's phrase
"leaves home and does not come back" toward a strict any-tonic rule is reading the dead one.
433 of 1021 candidates survive the surviving rule.

**These are `_moments`' figures, not the mine's.** The mine reports mean 1.6744 / sd 1.2015
from the raw sample; `_moments` recomputes from the file's rounded 4-dp masses and gets
1.6741 / 1.2006, and the gate below compares against `_moments`. Substituting the raw sample
figures here fails the assertion at load -- so these numbers are not interchangeable with the
mine's own report, however similar they look.

Split from `close_shape.py` so the gate reads as one table rather than as noise inside a
parser -- and because the numbers move only when the corpus is re-mined, while the parser
moves when the file's shape changes.
"""

# (label, expected, tolerance) for the mass sitting on each of the three commonest lengths.
# THE SINGLE-BAR CLOSE IS THE COMMON CASE, at 62%: it is the ordinary path, not the edge the
# 752 population's 42% made it look like.
_MASSES: tuple[tuple[int, float, float], ...] = (
    (1, 0.6236, 0.005),     # 270 of 433
    (2, 0.1986, 0.005),
    (3, 0.1178, 0.005),
)
# (label, quantile, expected) -- the first value whose cumulative mass reaches the quantile.
_QUANTILES: tuple[tuple[str, float, int], ...] = (
    ("p10", 0.10, 1), ("p25", 0.25, 1), ("median", 0.50, 1), ("p75", 0.75, 2),
    ("p90", 0.90, 3), ("p95", 0.95, 4), ("p99", 0.99, 5),
)
_POPULATION: int = 433
_MEAN: tuple[float, float] = (1.6741, 0.02)
_SD: tuple[float, float] = (1.2006, 0.02)
# The upper bound rests on ONE movement: the CDF runs 0.9977 at 6 bars then jumps to 1.0 at
# 15, with nothing in between. A guard against absurdity, never a length the draw is
# expected to reach.
_MIN_MAX: tuple[int, int] = (1, 15)


def _mass_at(*, cdf: tuple[tuple[int, float], ...], value: int) -> float:
    """The probability mass sitting exactly on *value*."""
    previous: float = 0.0
    for bars, cumulative in cdf:
        if bars == value:
            return cumulative - previous
        previous = cumulative
    return 0.0


def _quantile(*, cdf: tuple[tuple[int, float], ...], q: float) -> int:
    """The first value whose cumulative mass reaches *q*."""
    for bars, cumulative in cdf:
        if cumulative >= q:
            return bars
    return cdf[-1][0]


def _moments(*, cdf: tuple[tuple[int, float], ...]) -> tuple[float, float]:
    """The distribution's mean and standard deviation, from its per-value masses."""
    masses = [(bars, _mass_at(cdf=cdf, value=bars)) for bars, _c in cdf]
    mean = sum(bars * mass for bars, mass in masses)
    variance = sum(mass * (bars - mean) ** 2 for bars, mass in masses)
    return (mean, variance ** 0.5)


def assert_close_statistics(*, cdf: tuple[tuple[int, float], ...], population: int,
                            source: str) -> None:
    """Hold the mined CDF to every published figure of the 433-movement population."""
    assert population == _POPULATION, (
        f"{source}: population is {population}, expected {_POPULATION}; the close "
        f"statistics below are that population's and mean nothing against another")
    assert (cdf[0][0], cdf[-1][0]) == _MIN_MAX, (
        f"{source}: close length spans {cdf[0][0]}..{cdf[-1][0]}, expected "
        f"{_MIN_MAX[0]}..{_MIN_MAX[1]}")
    for value, expected, tolerance in _MASSES:
        found = _mass_at(cdf=cdf, value=value)
        assert abs(found - expected) <= tolerance, (
            f"{source}: mass at {value} bar(s) is {found:.4f}, expected "
            f"{expected} +/- {tolerance}")
    for label, q, expected in _QUANTILES:
        found = _quantile(cdf=cdf, q=q)
        assert found == expected, (
            f"{source}: {label} is {found}, expected {expected}")
    mean, sd = _moments(cdf=cdf)
    assert abs(mean - _MEAN[0]) <= _MEAN[1], (
        f"{source}: mean close length is {mean:.4f}, expected {_MEAN[0]} +/- {_MEAN[1]}")
    assert abs(sd - _SD[0]) <= _SD[1], (
        f"{source}: close-length sd is {sd:.4f}, expected {_SD[0]} +/- {_SD[1]}")
