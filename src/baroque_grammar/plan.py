"""Plan -- the immutable product of the single seeded draw (doc SS6 stage 4).

Emitted once by the planner draw and never mutated: the resolved leaf id, the
seed, the drawn home key, the bound mined cell, the drawn away-pole (None for a
single-key form), and whether a minor final takes a Picardy third. Everything
downstream (sizing, tonal-journey resolution, verb deployment) is a pure function
of this Plan + the GroundGrammar, so ``(node, seed)`` is byte-reproducible (A005).
"""
from dataclasses import dataclass

from baroque_grammar.mined_cell import MinedCell


@dataclass(frozen=True)
class Plan:
    node_id: str
    seed: int
    home_key: str
    cell: MinedCell
    away_pole: "str | None"
    picardy: bool
