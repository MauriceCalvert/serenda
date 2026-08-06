"""The close-length file's own falsifiability gate (S5.3's table).

Every published statistic of the 752-movement population, asserted against the mined CDF
at load. This is what stops a re-mine against a different population from silently
changing the close: a file that fails any of these is rejected with the statistic, the
expected value and the value found.

Split from `close_shape.py` so the gate reads as one table rather than as noise inside a
parser -- and because the numbers move only when the corpus is re-mined, while the parser
moves when the file's shape changes.
"""

# (label, expected, tolerance) for the mass sitting on each of the three commonest lengths.
_MASSES: tuple[tuple[int, float, float], ...] = (
    (1, 0.4229, 0.005),     # 318 of 752
    (2, 0.2400, 0.005),
    (3, 0.1400, 0.005),
)
# (label, quantile, expected) -- the first value whose cumulative mass reaches the quantile.
_QUANTILES: tuple[tuple[str, float, int], ...] = (
    ("p10", 0.10, 1), ("p25", 0.25, 1), ("median", 0.50, 2), ("p75", 0.75, 3),
    ("p90", 0.90, 5), ("p95", 0.95, 6), ("p99", 0.99, 10),
)
_POPULATION: int = 752
_MEAN: tuple[float, float] = (2.44, 0.02)
_SD: tuple[float, float] = (2.03, 0.02)
_MIN_MAX: tuple[int, int] = (1, 22)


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
    """Hold the mined CDF to every published figure of the 752-movement population."""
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
