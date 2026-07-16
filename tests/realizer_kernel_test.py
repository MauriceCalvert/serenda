"""Realizer distribution kernel + resolver tests (recipe_driven_realizer.md S10.5).

The selector is the load-bearing determinism claim, so it ships a golden (E005 mutation-resistant):
the spread reproduces the mined proportions EXACTLY over 100 consecutive picks, and rejects a
non-sum-100 distribution at construction. condition_currency clamps the mined 1/32 onto the 1/16
floor (merging weights, still summing to 100) and throws on an infeasible grain (L021).
"""
from collections import Counter

import pytest

from realizer.realize_context import KIND_CONTOUR, KIND_CURRENCY, Locus
from realizer.realize_dist import Dist, make_dist
from realizer.realize_resolve import condition_currency


# ---- Dist.spread / pick (technical) -----------------------------------------------------

def check_spread_reproduces_mined_proportions_exactly():
    d = make_dist(weights={16: 59, 8: 23, 32: 18})
    counts = Counter(d.spread())
    assert counts == {16: 59, 8: 23, 32: 18}          # finite-exact over 100 slots (S6.1)


def check_spread_is_a_golden_100_slot_array():
    # A fixed known array -- a one-key mutation of the apportionment must change it (E005).
    head = make_dist(weights={16: 59, 8: 23, 32: 18}).spread()[:10]
    assert head == (16, 8, 16, 32, 16, 16, 8, 16, 32, 16)


def check_pick_is_deterministic_and_consecutive():
    d = make_dist(weights={16: 59, 8: 23, 32: 18})
    assert d.pick(index=3) == d.pick(index=3)          # same index -> same key
    assert [d.pick(index=i) for i in range(5)] == list(d.spread()[:5])


def check_non_sum_100_distribution_is_rejected():
    with pytest.raises(AssertionError):
        Dist(pairs=((8, 40), (16, 57)))                # sums to 97, not 100 (NEG technical)


def check_unsorted_keys_are_rejected():
    with pytest.raises(AssertionError):
        Dist(pairs=((16, 59), (8, 23), (32, 18)))      # not ascending -> canonicalise via make_dist


# ---- condition_currency (technical) -----------------------------------------------------

def check_condition_clamps_1_32_onto_the_1_16_floor():
    conditioned = condition_currency(currency=make_dist(weights={16: 59, 8: 23, 32: 18}), base_subdivision=16)
    assert dict(conditioned.pairs) == {8: 23, 16: 77}   # the 18% at 1/32 merges into 1/16
    assert sum(w for _k, w in conditioned.pairs) == 100  # largest-remainder keeps the sum at 100


def check_condition_clamps_whole_note_denom_up_to_a_half():
    # V.hold's censored currency carries a whole-note (denom 1); it clamps to the 1/2 floor.
    conditioned = condition_currency(currency=make_dist(weights={4: 45, 2: 38, 1: 17}), base_subdivision=16)
    assert dict(conditioned.pairs) == {2: 55, 4: 45}    # 38 (1/2) + 17 (whole -> 1/2) = 55


def check_condition_rejects_non_positive_base_subdivision():
    with pytest.raises(AssertionError):
        condition_currency(currency=make_dist(weights={16: 100}), base_subdivision=0)


# ---- Locus.stream_index (determinism / decorrelation) -----------------------------------

def check_stream_index_decorrelates_fields_and_is_pure():
    locus = Locus(phrase_index=2, segment=0, span_start_bar=18, base_subdivision=16, is_minor=False)
    # different KINDs at the same ordinal must not collapse to the same index (independent phases).
    assert locus.stream_index(kind=KIND_CURRENCY, ordinal=0) != locus.stream_index(kind=KIND_CONTOUR, ordinal=0)
    # pure: same (kind, ordinal) -> same index.
    assert locus.stream_index(kind=KIND_CURRENCY, ordinal=3) == locus.stream_index(kind=KIND_CURRENCY, ordinal=3)
