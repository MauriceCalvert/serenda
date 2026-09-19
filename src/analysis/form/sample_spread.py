"""The SPREAD of a small sample, reported the way this corpus's mines report one.

Every population in this campaign is small -- fifteen inventions, four duetti -- and on a
sample that size a mean is a fiction and an interpolated quantile invents a value no piece
has. So the rule throughout is the repo's own `statistics.median_low` discipline: the number
written into an artefact is a value SOME MEMBER OF THE SAMPLE ACTUALLY HAS. `quantile` is
the nearest-rank form of that rule, and `per_work_spread` is what a per-piece distribution
is reported as: p10 / p50 / p90 over the works' OWN values, never one pooled mean.

`analysis.device.extract_canon_rhythm_table._quantile` is the same rule, written before this
module. It is deliberately NOT repointed here: canon work is closed by operator ruling
(2026-09-14) and a refactor of a canon module is exactly the out-of-scope diff that ruling
forbids. The fold-in is a `workflow/todo.md` item.
"""
from __future__ import annotations

# The three points a per-piece distribution is reported at. A ceiling read off a corpus is
# read off the upper one, never off a mean.
SPREAD_QUANTILES: tuple[float, float, float] = (0.1, 0.5, 0.9)


def quantile(values: list, q: float) -> object:
    """The nearest-rank quantile of a non-empty sample: an element, never an average."""
    assert values, "a quantile needs at least one sample"
    assert 0.0 <= q <= 1.0, f"a quantile is in [0, 1], got {q}"
    ordered: list = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def per_work_spread(values: list) -> list:
    """`[p10, p50, p90]` of a per-work sample, each a value some work actually has."""
    return [quantile(values, q) for q in SPREAD_QUANTILES]
