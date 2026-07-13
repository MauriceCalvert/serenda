"""GroundGrammar -- the single effective grammar a chain resolves to (doc SS2.7).

The product of RESOLVE: one node's folded constraints (a point in the product
lattice), its folded sentence (holes bound, type-checked to Accept), its cascaded
defaults, the ordered seed_surface the planner may draw, the accepting final
Sigma, and whether the leaf is instantiable (only instantiable leaves accept a
seed). Frozen (L022) -- it is a pure value, reproducible from (registry, leaf_id).
"""
from dataclasses import dataclass

from baroque_grammar.constraint_map import ConstraintMap
from baroque_grammar.phase import Phase
from baroque_grammar.sigma_state import Sigma


@dataclass(frozen=True)
class GroundGrammar:
    node_id: str
    constraints: ConstraintMap
    sentence: tuple[Phase, ...]
    defaults: tuple[tuple[str, object], ...]
    seed_surface: tuple[str, ...]
    sigma_end: Sigma
    instantiable: bool
