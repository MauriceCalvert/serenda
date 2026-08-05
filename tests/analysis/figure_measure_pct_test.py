"""`pct` emits SELECTABLE weights (the mined-distribution contract, realize_dist.Dist).

The mine's weights are read as selection weights spread over exactly 100 slots, each asserted to
be in 1..100. A category whose share rounds below one weight cannot be represented there, so it is
dropped rather than emitted as 0 -- a 0 would name a vocabulary member the realizer can never pick
while claiming the observed category never happens. The sum must stay exactly 100 regardless.
"""
import collections

from analysis.device.figure_measure import pct


def check_sub_one_percent_category_is_dropped_not_zeroed():
    """The real F.arpeggio case: 269 runs whose 32nd share is under half a percent. Emitting
    `32: 0` is what broke the load of the first inventions mine."""
    counts = collections.Counter({8: 800, 16: 396, 32: 3})
    out = pct(counts)
    assert 32 not in out, "a category under the spread's resolution is absent, never 0"
    assert sum(out.values()) == 100, "dropping a zero must not disturb the sum"


def check_weights_sum_to_100_and_are_selectable():
    for counts in (
        collections.Counter({16: 1}),                          # one category takes all 100
        collections.Counter({8: 1, 16: 1, 32: 1}),             # thirds: largest-remainder
        collections.Counter({1: 500, 2: 3, 4: 2, 8: 1, 16: 1}),  # top-k truncation + a tail
    ):
        out = pct(counts)
        assert sum(out.values()) == 100
        assert all(1 <= w <= 100 for w in out.values()), out


def check_empty_counter_yields_nothing():
    assert pct(collections.Counter()) == {}
