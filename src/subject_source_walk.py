"""Where a brief's seed-indexed library walk begins (`subject_source_dcp_select._select_row`).

A draw from the THREE-LINE frame -- the woven pieces: `min(thematic_voices, WEAVE_LINE_COUNT)` lines -- starts at the
seed's golden-ratio stride, so neighbouring seeds begin far apart in the pool and do not walk into the same first
admissible subject (his "spread them", 2026-10-06, `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S21). Every two-line
draw starts at the seed itself, as it always has.
"""
from common.constants import WEAVE_LINE_COUNT
from common.domain import ResolvedBrief

# The golden-ratio conjugate: a stride of round(n * this) spaces consecutive seeds as far apart in a pool of n as any
# fixed stride can.
_GOLDEN_CONJUGATE: float = 0.6180339887498949


def walk_start(*, brief: ResolvedBrief, n: int) -> int:
    """The pool index (of *n*) the seed-indexed walk begins at (module docstring)."""
    if min(brief.thematic_voices, WEAVE_LINE_COUNT) < WEAVE_LINE_COUNT:
        return brief.seed
    stride: int = max(1, round(n * _GOLDEN_CONJUGATE))  # lawcheck: L028 a pool-index stride, not a musical quantity
    return brief.seed * stride % n  # lawcheck: L028 deterministic pool index, not a musical quantity
