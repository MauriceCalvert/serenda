"""The TIME-WEIGHTED quantile: the parts census's definition of a part's home (its time-weighted median) and band
(its time-weighted 10th-90th percentile), `docs/Tier4_Specs/nvoice_parts_census.md` S6.

One definition (L017) for the census that mines Bach's homes (`tools/research/nvoice_parts_homes`) and the engine that holds
a drawn part to its home (`weave.weave_home_median`, his R16): the value at which the running weight, in value order,
first reaches *q* of the total.
"""
from collections.abc import Sequence


def weighted_quantile(pairs: Sequence[tuple[int, float]], q: float) -> float:
    """The *q*-quantile of the (value, weight) *pairs*, weighted (module docstring); refused on an empty sample."""
    assert pairs, "a time-weighted quantile of nothing: a part that never sounds has no home"
    assert 0.0 <= q <= 1.0, f"a quantile lies in [0, 1], got {q}"
    ordered = sorted(pairs)
    total: float = sum(w for _, w in ordered)
    acc: float = 0.0
    for value, weight in ordered:
        acc += weight
        if acc >= q * total:
            return float(value)
    return float(ordered[-1][0])
