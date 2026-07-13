"""The per-dimension meet dispatcher and the narrow-only fold step (doc SS2.2).

``narrow`` folds one node's declared value for a dimension against the accumulated
meet of its ancestors. It enforces the two invariants that make specialisation
monotone:

  * EMPTY meet  -> two constraints contradict (a located hard error).
  * WIDENING    -> the meet differs from the incoming value, i.e. the child
    re-admits what an ancestor forbade (``meet(x, acc) == x`` iff ``x`` is
    already <= ``acc``; a standard lattice identity). Also a located hard error.

Dispatch is a declarative table on LatticeKind (A001: no if-chain). The meet is
commutative + associative + idempotent per kind, so the accumulated ``C*`` is
independent of fold order (SS2.2) -- ``narrow`` only pins the DIAGNOSIS to the
node that overreached.
"""
from baroque_grammar import (
    lattice_conjunction,
    lattice_interval,
    lattice_min,
    lattice_refines,
    lattice_set,
)
from baroque_grammar.dimension_schema import LatticeKind, spec_for
from baroque_grammar.grammar_errors import empty_meet_msg, widening_msg

_MEET = {
    LatticeKind.SET: lattice_set.meet,
    LatticeKind.INTERVAL: lattice_interval.meet,
    LatticeKind.MIN: lattice_min.meet,
    LatticeKind.CONJUNCTION: lattice_conjunction.meet,
    LatticeKind.REFINES: lattice_refines.meet,
}
_EMPTY = {
    LatticeKind.SET: lattice_set.is_empty,
    LatticeKind.INTERVAL: lattice_interval.is_empty,
    LatticeKind.MIN: lattice_min.is_empty,
    LatticeKind.CONJUNCTION: lattice_conjunction.is_empty,
    LatticeKind.REFINES: lattice_refines.is_empty,
}
# The ordered kinds declare a FULL value and meet by intersection, so
# ``meet(x, acc) != x`` detects a child re-admitting a forbidden token (widening).
# CONJUNCTION declares DELTA clauses and meets by UNION -- it can only ADD
# constraints, so widening (clause removal) is structurally unrepresentable and
# there is no fold-level check; its reject is the empty POOL at pool build (SS7.4).
_CHECKS_WIDENING = {
    LatticeKind.SET: True,
    LatticeKind.INTERVAL: True,
    LatticeKind.MIN: True,
    LatticeKind.CONJUNCTION: False,
    LatticeKind.REFINES: True,
}


def meet_values(*, dimension: str, a: object, b: object) -> object:
    """The bare meet of two values for a dimension (no narrow-only check)."""
    kind: LatticeKind = spec_for(dimension=dimension).kind
    assert kind in _MEET, (
        f"dimension {dimension!r} is a DEFAULT (kind {kind}); defaults cascade, "
        f"they do not meet -- fold it through the default cascade, not the lattice"
    )
    return _MEET[kind](a=a, b=b)


def narrow(*, node: str, dimension: str, incoming: object, acc: object) -> object:
    """Fold ``incoming`` (this node) against ``acc`` (ancestors): reject empty and
    widening, else return the narrowed meet."""
    kind: LatticeKind = spec_for(dimension=dimension).kind
    result: object = meet_values(dimension=dimension, a=incoming, b=acc)
    assert not _EMPTY[kind](value=result), empty_meet_msg(node=node, dimension=dimension)
    if _CHECKS_WIDENING[kind]:
        assert result == incoming, widening_msg(node=node, dimension=dimension)
    return result
