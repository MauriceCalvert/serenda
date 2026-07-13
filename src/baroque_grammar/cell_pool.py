"""Build the admissible-cell pool + the read-only empty-pool diagnostic (doc SS6 stage 3, SS8.10).

The pool is the mined cells whose trait profile satisfies the resolved cell_traits
conjunction (``required <= cell.traits``). An empty pool is a hard error, never a
fabricated fallback (L021) -- and the message is the operator-requested read-only
DIAGNOSTIC (doc SS8 decision 10): it names which required trait no cell carries,
so "fix at source" is actionable. Pool order is preserved from the (name-sorted)
input, keeping the downstream draw deterministic.
"""
from baroque_grammar.mined_cell import MinedCell


def build_pool(
    *, cells: list[MinedCell], required_traits: frozenset[str],
) -> list[MinedCell]:
    """The mined cells satisfying every required trait; empty is a located error."""
    pool = [cell for cell in cells if required_traits <= cell.traits]
    assert pool, _empty_diagnostic(cells=cells, required=required_traits)
    return pool


def _empty_diagnostic(*, cells: list[MinedCell], required: frozenset[str]) -> str:
    missing = sorted(t for t in required if not any(t in c.traits for c in cells))
    return (
        f"cell pool EMPTY for required traits {sorted(required)}: no mined cell "
        f"carries {missing or 'this trait conjunction'} -- mine more cells or relax "
        f"the trait at its source node (read-only diagnostic, doc SS8 decision 10; "
        f"never a degrading fallback, L021)")
