"""The single seeded draw over the canonically-ordered seed_surface (doc SS6 stage 4).

Stage 4 is the SOLE randomness and fires before a single note exists. One
``random.Random(seed)`` is drawn in the fixed seed_surface field order (home_key,
cell, away_pole, ..., picardy), so ``(node, seed)`` yields a byte-identical Plan
(A005). A field absent from the leaf's seed_surface resolves to its single value
and consumes no RNG, so each node has a fixed draw sequence. Only an instantiable
leaf accepts a seed.
"""
import random

from baroque_grammar.cell_pool import build_pool
from baroque_grammar.ground_grammar import GroundGrammar
from baroque_grammar.mined_cell import MinedCell
from baroque_grammar.plan import Plan

_HOME_KEY, _CELL, _AWAY, _PICARDY = "home_key", "cell", "away_pole", "picardy"


def _pick(*, rng: random.Random, options: tuple[str, ...]) -> str:
    assert options, "a seed_surface draw needs a non-empty option list"
    return options[rng.randrange(len(options))]


def _is_minor(*, ground: GroundGrammar) -> bool:
    return ground.constraints.get(dimension="mode") == frozenset({"minor"})


def draw_plan(
    *, ground: GroundGrammar, cells: list[MinedCell], seed: int,
    home_keys: tuple[str, ...], away_poles: tuple[str, ...],
) -> Plan:
    """Draw one immutable Plan for an instantiable leaf (the A005 draw)."""
    assert ground.instantiable, (
        f"node {ground.node_id!r} is abstract -- only instantiable leaves take a seed")
    surface = frozenset(ground.seed_surface)
    rng = random.Random(seed)
    home_key = _pick(rng=rng, options=home_keys) if _HOME_KEY in surface else home_keys[0]
    pool = build_pool(
        cells=cells, required_traits=ground.constraints.get(dimension="cell_traits") or frozenset())
    cell = pool[rng.randrange(len(pool))] if _CELL in surface else pool[0]
    away = _pick(rng=rng, options=away_poles) if _AWAY in surface else None
    picardy = _is_minor(ground=ground) and _PICARDY in surface
    return Plan(
        node_id=ground.node_id, seed=seed, home_key=home_key, cell=cell,
        away_pole=away, picardy=picardy)
