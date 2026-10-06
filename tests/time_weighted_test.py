"""The time-weighted quantile (``common.time_weighted``), the census's home measure and his R16's (one definition)."""
import pytest

from common.time_weighted import weighted_quantile


def check_the_median_takes_the_weight_not_the_count() -> None:
    assert weighted_quantile([(60, 3.0), (72, 1.0)], 0.5) == 60
    assert weighted_quantile([(60, 1.0), (72, 3.0)], 0.5) == 72


def check_the_band_ends_are_its_low_and_high_quantiles() -> None:
    pairs = [(p, 1.0) for p in range(60, 70)]
    assert (weighted_quantile(pairs, 0.1), weighted_quantile(pairs, 0.9)) == (60, 68)


def check_an_empty_sample_and_an_off_range_quantile_are_refused() -> None:
    with pytest.raises(AssertionError, match="never sounds"):
        weighted_quantile([], 0.5)
    with pytest.raises(AssertionError, match="quantile lies"):
        weighted_quantile([(60, 1.0)], 1.5)
