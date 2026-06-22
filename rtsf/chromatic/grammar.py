"""Layer 1 - the Rohrmeier grammar (the spine): coherence by construction.

A probabilistic recursive grammar over functional harmony (T/PD/D within a
key), after Rohrmeier's Generative Syntax Model. Harmony is a TREE, not a
chain: the yield is a ChordRegion sequence, but reducibility (Layer 3) scores
the tree. Chromaticism enters as recursive tonicization - a region re-roots
into a new key by a unary production whose key-transform carries a remoteness
cost; stacking them reaches remote keys by individually-licensed local moves,
which is exactly why the result sounds intentional (s3.1).

Determinism (A005): the planner draws a derivation under a seed; the engine is
the only place RNG enters. The grammar is loaded from YAML (A003); the engine
is generic over the production set - it dispatches on each production's
arity/lhs, not on a hard-coded if-chain over rule ids (A001).
"""

import logging
import math
import random
from pathlib import Path

import yaml

from subject_generator.harmony import parse_key

from chromatic.constants import (
    GRAMMAR_MAX_DEPTH,
    GRAMMAR_PATH_PARTS,
    MAX_REMOTENESS,
    NONTERMINALS,
    TERMINAL_FUNCTIONS,
    TERMINATING_NONTERMINALS,
)
from chromatic.cp_types import (
    ChordRegion,
    Derivation,
    KeyTransform,
    Production,
    ProductionNode,
)
from chromatic.keys import apply_transform

_logger: logging.Logger = logging.getLogger(__name__)

_HERE: Path = Path(__file__).resolve().parent.parent   # rtsf/
_GRAMMAR_PATH: Path = _HERE.joinpath(*GRAMMAR_PATH_PARTS)

_GRAMMAR_CACHE: tuple[Production, ...] | None = None


# ---------------------------------------------------------------------------
# Loading and validation (assume the YAML is faulty: defensive)
# ---------------------------------------------------------------------------


def _parse_production(raw: dict) -> Production:
    assert "id" in raw and "lhs" in raw and "rhs" in raw, (
        f"production missing id/lhs/rhs: {raw}"
    )
    lhs: str = str(raw["lhs"])
    assert lhs in NONTERMINALS, f"production {raw['id']}: lhs {lhs!r} not a nonterminal"
    rhs: tuple[str, ...] = tuple(str(s) for s in raw["rhs"])
    assert len(rhs) <= 2, f"production {raw['id']}: arity {len(rhs)} > 2 unsupported"
    for s in rhs:
        assert s in NONTERMINALS, f"production {raw['id']}: rhs symbol {s!r} unknown"
    weight: float = float(raw["weight"])
    assert weight > 0.0, f"production {raw['id']}: weight {weight} must be > 0"
    remoteness: int = int(raw["remoteness"])
    assert remoteness >= 0, f"production {raw['id']}: remoteness {remoteness} < 0"
    transform: KeyTransform = KeyTransform(
        kind=str(raw["transform"]), param=str(raw.get("param", "")),
    )
    emits_raw = raw.get("emits")
    emits: tuple[str, str] | None
    if emits_raw is None:
        emits = None
        assert len(rhs) >= 1, (
            f"production {raw['id']}: a terminal (rhs []) must declare emits"
        )
    else:
        assert len(rhs) == 0, (
            f"production {raw['id']}: emits is only for terminals (rhs [])"
        )
        assert len(emits_raw) == 2, f"production {raw['id']}: emits must be [numeral, function]"
        numeral, function = str(emits_raw[0]), str(emits_raw[1])
        assert function in TERMINAL_FUNCTIONS, (
            f"production {raw['id']}: emit function {function!r} not in "
            f"{sorted(TERMINAL_FUNCTIONS)}"
        )
        emits = (numeral, function)
    pivot: str | None = None if raw.get("pivot") is None else str(raw["pivot"])
    max_budget: int | None = (
        None if raw.get("max_budget") is None else int(raw["max_budget"])
    )
    assert max_budget is None or max_budget >= 2, (
        f"production {raw['id']}: max_budget {max_budget} must be >= 2 (an "
        f"expander needs at least 2 leaves)"
    )
    return Production(
        id=str(raw["id"]), lhs=lhs, rhs=rhs, weight=weight,
        key_transform=transform, remoteness=remoteness, emits=emits,
        pivot_chord=pivot, max_budget=max_budget,
    )


def load_grammar() -> tuple[Production, ...]:
    """Load and validate the closed production set (cached)."""
    global _GRAMMAR_CACHE
    if _GRAMMAR_CACHE is not None:
        return _GRAMMAR_CACHE
    assert _GRAMMAR_PATH.exists(), f"grammar file not found: {_GRAMMAR_PATH}"
    with _GRAMMAR_PATH.open(encoding="ascii") as fh:
        raw: dict = yaml.safe_load(fh)
    assert "productions" in raw, f"grammar {_GRAMMAR_PATH} missing 'productions'"
    prods: tuple[Production, ...] = tuple(
        _parse_production(raw=p) for p in raw["productions"]
    )
    ids: list[str] = [p.id for p in prods]
    assert len(ids) == len(set(ids)), f"duplicate production ids in {ids}"
    # Every nonterminal that can be reached must be derivable to a terminal:
    # each lhs needs at least one terminal production OR a binary/unary path.
    by_lhs: dict[str, list[Production]] = {}
    for p in prods:
        by_lhs.setdefault(p.lhs, []).append(p)
    for symbol in ("Piece", "TR", "CAD", "T", "PD", "D"):
        assert symbol in by_lhs, f"no production for reachable nonterminal {symbol!r}"
    # Termination guarantee: every nonterminal reachable from a budget-1 node
    # must have a terminal production, else the engine cannot bottom out. (CAD
    # and Piece are only ever reached at budget >= 2, so they need none.)
    for symbol in TERMINATING_NONTERMINALS:
        has_terminal: bool = any(len(p.rhs) == 0 for p in by_lhs[symbol])
        assert has_terminal, (
            f"nonterminal {symbol!r} has no terminal production; the engine "
            f"cannot terminate it at budget 1"
        )
    _GRAMMAR_CACHE = prods
    return prods


def _by_lhs(prods: tuple[Production, ...]) -> dict[str, list[Production]]:
    out: dict[str, list[Production]] = {}
    for p in prods:
        out.setdefault(p.lhs, []).append(p)
    return out


# ---------------------------------------------------------------------------
# Derivation (the seeded PCFG draw)
# ---------------------------------------------------------------------------


def _terminal_only(symbol: str, by_lhs: dict[str, list[Production]]) -> bool:
    """True if *symbol* has only terminal productions (PD, T): it always
    yields exactly one leaf, regardless of budget."""
    return all(len(q.rhs) == 0 for q in by_lhs[symbol])


def _is_legal(
    p: Production,
    symbol: str,
    budget: int,
    remoteness: int,
    depth: int,
    locked: bool,
    by_lhs: dict[str, list[Production]],
) -> bool:
    """Precondition gate. Budget is the EXACT number of leaf regions the node
    must yield, so the panel fills its requested span:

    - A terminal (1 leaf) is legal only when budget == 1, OR when the symbol
      has no expander at all (PD, T - always one leaf). This stops a region
      collapsing to a trivial tonic before the span is filled.
    - An expander (binary / unary) is legal only when budget >= 2, within the
      depth guard (L011), and - for a unary tonicization - with remoteness
      headroom under the cap.

    The legal set is never empty: at budget == 1 the terminal is legal; at
    budget >= 2 the symbol's expanders are legal (every expandable symbol has
    one with arity reachable at that budget)."""
    if len(p.rhs) == 0:
        return budget <= 1 or _terminal_only(symbol=symbol, by_lhs=by_lhs)
    if p.max_budget is not None and budget > p.max_budget:
        # A local cadence / pre-dominant only fits a small span; larger spans
        # are filled by prolongation, whose leaves are these small structures.
        return False
    if len(p.rhs) == 2:
        # Binary expanders split (and so strictly reduce) the budget, which is
        # what guarantees termination - never depth-gated, so the legal set is
        # never empty at the depth backstop. Need >= 2 leaves to split.
        return budget >= 2
    # Unary (tonicization / pivot): re-roots without consuming budget, so it is
    # the only infinite-recursion risk - and the way a single region becomes a
    # remote tonic, so it is legal even at budget 1. Forbidden inside the locked
    # home-cadence frame (the close stays in the home key - no tritone-sub
    # surprises in the cadence). Otherwise gated on the depth backstop (L011)
    # and on remoteness headroom under the cap.
    assert len(p.rhs) == 1
    if locked:
        return False
    if depth >= GRAMMAR_MAX_DEPTH:
        return False
    return remoteness + p.remoteness <= MAX_REMOTENESS


def _budget_cap(symbol: str, by_lhs: dict[str, list[Production]]) -> int | None:
    """The largest budget *symbol* can usefully absorb: None (unbounded) if any
    of its productions has no max_budget; otherwise the max ceiling. A capped
    symbol (CAD - the home cadence) takes a bounded slice and leaves the rest
    of the panel to the unbounded body (TR)."""
    caps: list[int | None] = [p.max_budget for p in by_lhs[symbol]]
    if any(c is None for c in caps):
        return None
    return max(c for c in caps if c is not None)


def _child_budgets(
    production: Production,
    budget: int,
    by_lhs: dict[str, list[Production]],
) -> list[int]:
    """Partition *budget* across a production's children so the subtree yields
    exactly *budget* leaves. A unary child re-roots the same span (keeps the
    budget). In a binary production each terminal-only child (PD, T) takes one
    leaf; the remainder goes to the flexible children, a budget-capped one
    (CAD) taking a bounded slice and an uncapped one (TR, D) the rest."""
    if len(production.rhs) == 1:
        return [budget]
    flex: list[int] = [
        i for i, s in enumerate(production.rhs)
        if not _terminal_only(symbol=s, by_lhs=by_lhs)
    ]
    fixed: int = len(production.rhs) - len(flex)
    remainder: int = budget - fixed
    assert remainder >= len(flex), (
        f"production {production.id}: budget {budget} cannot feed "
        f"{len(flex)} flexible children plus {fixed} fixed leaves"
    )
    out: list[int] = [1] * len(production.rhs)
    if len(flex) == 1:
        out[flex[0]] = remainder
        return out
    assert len(flex) == 2, f"production {production.id}: arity > 2 unsupported"
    cap0: int | None = _budget_cap(symbol=production.rhs[flex[0]], by_lhs=by_lhs)
    cap1: int | None = _budget_cap(symbol=production.rhs[flex[1]], by_lhs=by_lhs)
    if cap0 is not None and cap1 is None:
        out[flex[0]] = min(cap0, remainder - 1)
        out[flex[1]] = remainder - out[flex[0]]
    elif cap1 is not None and cap0 is None:
        out[flex[1]] = min(cap1, remainder - 1)
        out[flex[0]] = remainder - out[flex[1]]
    else:
        half: int = remainder // 2
        out[flex[0]] = half
        out[flex[1]] = remainder - half
    return out


def _draw(
    candidates: list[Production],
    rng: random.Random,
) -> tuple[Production, float]:
    """Draw one production proportional to weight; return it with the log of
    its conditional probability given the legal set (the PCFG contribution to
    R(tree))."""
    total: float = sum(p.weight for p in candidates)
    assert total > 0.0, "legal production set has zero total weight"
    target: float = rng.random() * total
    cumulative: float = 0.0
    for p in candidates:
        cumulative += p.weight
        if target < cumulative:
            return p, math.log(p.weight / total)
    last: Production = candidates[-1]
    return last, math.log(last.weight / total)


def _expand(
    symbol: str,
    key: str,
    budget: int,
    remoteness: int,
    depth: int,
    locked: bool,
    by_lhs: dict[str, list[Production]],
    rng: random.Random,
    logp_acc: list[float],
) -> ProductionNode:
    assert symbol in by_lhs, f"no production for symbol {symbol!r}"
    legal: list[Production] = [
        p for p in by_lhs[symbol]
        if _is_legal(
            p=p, symbol=symbol, budget=budget, remoteness=remoteness,
            depth=depth, locked=locked, by_lhs=by_lhs,
        )
    ]
    assert legal, (
        f"no legal production for {symbol!r} at budget {budget} remoteness "
        f"{remoteness} depth {depth} (a terminal must always be legal)"
    )
    chosen, logp = _draw(candidates=legal, rng=rng)
    logp_acc[0] += logp

    if len(chosen.rhs) == 0:
        assert chosen.emits is not None
        numeral, function = chosen.emits
        region: ChordRegion = ChordRegion(
            numeral=numeral, function=function, key=key, remoteness=remoteness,
        )
        return ProductionNode(
            symbol=symbol, key=key, production_id=chosen.id,
            children=(), region=region,
        )

    child_key: str = apply_transform(key=key, transform=chosen.key_transform)
    child_remoteness: int = remoteness + chosen.remoteness
    budgets: list[int] = _child_budgets(
        production=chosen, budget=budget, by_lhs=by_lhs,
    )
    children: list[ProductionNode] = [
        _expand(
            symbol=rhs_symbol, key=child_key, budget=child_budget,
            remoteness=child_remoteness, depth=depth + 1,
            # The home-cadence frame and everything under it is locked against
            # re-rooting, so the close stays in the home key.
            locked=locked or rhs_symbol == "CAD",
            by_lhs=by_lhs, rng=rng, logp_acc=logp_acc,
        )
        for rhs_symbol, child_budget in zip(chosen.rhs, budgets)
    ]
    return ProductionNode(
        symbol=symbol, key=key, production_id=chosen.id,
        children=tuple(children), region=None,
    )


def _yield_regions(node: ProductionNode) -> list[ChordRegion]:
    if node.region is not None:
        return [node.region]
    out: list[ChordRegion] = []
    for c in node.children:
        out.extend(_yield_regions(node=c))
    return out


def derive(home_key: str, budget: int, seed: int) -> Derivation:
    """Draw one derivation rooted at Piece in *home_key* under *seed*.

    *budget* is the EXACT number of leaf regions (bars) the panel must fill, so
    every candidate spans the same panel and the reducibility comparison is
    fair (a derivation cannot win by collapsing to a trivial tonic). The yield
    is the harmonic skeleton (time-ordered ChordRegions); the tree is retained
    because reducibility scores the tree, not the flat sequence."""
    assert budget >= 3, (
        f"panel budget {budget} must be >= 3 (the home-cadence frame takes 2-3 "
        f"of the bars; the wandering body needs at least one)"
    )
    parse_key(key=home_key)   # validate the key string up front
    prods: tuple[Production, ...] = load_grammar()
    by_lhs: dict[str, list[Production]] = _by_lhs(prods=prods)
    rng: random.Random = random.Random(seed)
    logp_acc: list[float] = [0.0]
    tree: ProductionNode = _expand(
        symbol="Piece", key=home_key, budget=budget, remoteness=0, depth=0,
        locked=False, by_lhs=by_lhs, rng=rng, logp_acc=logp_acc,
    )
    regions: tuple[ChordRegion, ...] = tuple(_yield_regions(node=tree))
    assert len(regions) == budget, (
        f"derivation yielded {len(regions)} regions, budget asked for {budget} "
        f"(the exact-fill invariant is broken)"
    )
    return Derivation(tree=tree, regions=regions, logprob=logp_acc[0])


# ---------------------------------------------------------------------------
# Tree validator (the grammar's falsifiable check, s10)
# ---------------------------------------------------------------------------


def _validate_node(
    node: ProductionNode,
    expected_remoteness: int,
    by_id: dict[str, Production],
) -> str | None:
    """First violation message, or None if *node* and its subtree are a
    licensed derivation. An unlicensed key jump - a child in a key the
    parent's production does not reach - is exactly what this rejects."""
    if node.production_id not in by_id:
        return f"unknown production id {node.production_id!r}"
    p: Production = by_id[node.production_id]
    if p.lhs != node.symbol:
        return f"production {p.id} has lhs {p.lhs!r} but node symbol is {node.symbol!r}"
    if len(node.children) != len(p.rhs):
        return f"production {p.id}: {len(node.children)} children, rhs arity {len(p.rhs)}"
    if len(p.rhs) == 0:
        if node.region is None:
            return f"terminal production {p.id} but node has no region"
        assert p.emits is not None
        if (node.region.numeral, node.region.function) != p.emits:
            return f"region {(node.region.numeral, node.region.function)} != emits {p.emits}"
        if node.region.key != node.key:
            return f"region key {node.region.key!r} != node key {node.key!r}"
        if node.region.remoteness != expected_remoteness:
            return (
                f"region remoteness {node.region.remoteness} != expected "
                f"{expected_remoteness}"
            )
        return None
    if node.region is not None:
        return f"non-terminal production {p.id} but node carries a region"
    child_key: str = apply_transform(key=node.key, transform=p.key_transform)
    child_remoteness: int = expected_remoteness + p.remoteness
    for child, rhs_symbol in zip(node.children, p.rhs):
        if child.symbol != rhs_symbol:
            return f"child symbol {child.symbol!r} != rhs {rhs_symbol!r}"
        if child.key != child_key:
            return (
                f"unlicensed key: child of {p.id} is in {child.key!r}, but the "
                f"production reaches {child_key!r} from {node.key!r}"
            )
        violation: str | None = _validate_node(
            node=child, expected_remoteness=child_remoteness, by_id=by_id,
        )
        if violation is not None:
            return violation
    return None


def validate_tree(tree: ProductionNode) -> bool:
    """True iff *tree* is a licensed derivation of the loaded grammar.

    A hand-built tree that skips a preparation (a remote leaf with no
    licensing tonicization parent) makes a child key disagree with its
    parent production's transform and is rejected here."""
    prods: tuple[Production, ...] = load_grammar()
    by_id: dict[str, Production] = {p.id: p for p in prods}
    violation: str | None = _validate_node(
        node=tree, expected_remoteness=0, by_id=by_id,
    )
    if violation is not None:
        _logger.debug("tree rejected: %s", violation)
        return False
    return True
