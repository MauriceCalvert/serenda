"""Fold a chain's constraint declarations into one ConstraintMap (doc SS2.2).

``fold_constraints`` walks the fold layers (spine root->leaf, then mixins in
precedence rank) and meets each declared CONSTRAINT value against the accumulated
map. The FIRST setter of a dimension installs it unchecked (nothing to widen);
every later setter goes through ``narrow`` (empty + narrow-only checks). Defaults
never appear here -- a default leaking into a constraint layer is a modelling
error, asserted at source, not silently skipped (L021).
"""
from baroque_grammar.constraint_map import ConstraintMap, constraint_map
from baroque_grammar.dimension_schema import is_constraint
from baroque_grammar.lattice_meet import narrow


def fold_constraints(*, layers: list[tuple[str, dict]]) -> ConstraintMap:
    """Meet-fold ``layers`` (each ``(node_id, declared)``) into one ConstraintMap."""
    acc: dict[str, object] = {}
    for node_id, declared in layers:
        for dimension, value in declared.items():
            assert is_constraint(dimension=dimension), (
                f"node {node_id!r} declares {dimension!r} as a constraint, but the "
                f"schema classes it DEFAULT -- move it to the node's defaults"
            )
            if dimension not in acc:
                acc[dimension] = value
                continue
            acc[dimension] = narrow(
                node=node_id, dimension=dimension, incoming=value, acc=acc[dimension],
            )
    return constraint_map(mapping=acc)
