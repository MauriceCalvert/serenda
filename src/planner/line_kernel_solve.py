"""L, the planned line (docs/Tier3_Design/figure_memory.md S4.3): one EXACT Viterbi per segment over G's
shared onsets, against a fixed runner (the 2026-06-23 layering, S4.5).

L judges the SOUNDING surface (A.0 R33): the fixed notes as the caller spelled them, G's notes at their `sounds`, and
a departure -- spelling-neutral by the pruning -- at its natural pitch. The objective is lexicographic:
1. CLASS: the metric-class members in L's view (`find_pair_metric_parallels`), each charged to the latest
   second-voice onset whose note forms it; `priced=False` drops this tier, and L is then G (A.0 R6);
2. CHANGES: the onsets where L differs from G;
3. the rankers' own order, read in time: at the first onset where two lines differ, the choice ranked
   better under that line's own state wins, computed exactly by the per-layer ordinal.

Every protection is relative to G and decline-only, so G is always a path: a layer with no node is a
refusal (L030), never a repair. The finished line passes the final assert (`line_kernel_assert`) before it
is returned, with its PROVENANCE (`line_kernel_cures`): per departure the members its run cures, and per member
L keeps the protection that blocks every cure, charged to its latest planned note (S3.5, S7.5). An unpriced L is G
(A.0 R6) and records none. `count_line` is the forward pass alone (S4.3 "Forward pass first"): every state and edge the
Viterbi walks, counted per onset, with no choice stored. `domain` is the runtime stop's smaller exact
domain D_d (A.0 R23): the lines that read at most d departures at any transition; None is the full one.
"""
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from common.domain import Note
from common.domain_line_plan import MemberRef, Residual
from planner.line_kernel import Layer, ordinals, where
from planner.line_kernel_assert import assert_line
from planner.line_kernel_cures import Provenance, provenance
from planner.line_kernel_edge import START, Key, Memo, edges
from planner.line_kernel_probe import solved
from planner.line_kernel_segment import Prepared, prepare


@dataclass(frozen=True)
class LineSolve:
    """L over one segment: its position and NATURAL pitch per layer (the planned note; a departure sounds it, A.0 R33),
    the layers where it departs from G, its CLASS total (the members in view, constant ones included) as the checker
    counts them on its sounding line, the members each departure's run cures (aligned with `departures`), and each
    residual with the layer it is charged to."""
    picks: tuple[int, ...]
    midis: tuple[int, ...]
    departures: tuple[int, ...]
    members: int
    cures: tuple[tuple[MemberRef, ...], ...]
    residuals: tuple[tuple[int, Residual], ...]


@dataclass(frozen=True)
class LayerCount:
    """The forward pass at one onset: the distinct nodes it reaches and the admissible edges into them."""
    states: int
    edges: int


@dataclass(frozen=True)
class _Node:
    members: int
    changes: int
    ordinal: int
    parent: "_Node | None"
    pick: int


def _refusal(prep: Prepared, m: int) -> str:
    return (f"L: no admissible node at {where(prep.layers[m].place)} -- G is always a path, so the adapter's "
            f"keys, its states or its veto disagree with G's own line there (L030: refused, never repaired)")


def _layer(prep: Prepared, m: int, frontier: Mapping[Key, _Node], *, priced: bool,
           domain: int | None) -> dict[Key, _Node]:
    """One layer of the Viterbi: each key's best arrival under the objective, then the per-layer ordinal."""
    memo: Memo = {}
    best: dict[Key, tuple[tuple[int, int, int, int], _Node, int, int, int]] = {}
    for key, node in frontier.items():
        for edge in edges(prep, m, key, domain=domain, memo=memo):
            members: int = node.members + edge.members
            changes: int = node.changes + (edge.pick != prep.layers[m].pick)
            rank: tuple[int, int, int, int] = (members if priced else 0, changes, node.ordinal, edge.rank)
            if edge.key not in best or rank < best[edge.key][0]:
                best[edge.key] = (rank, node, edge.pick, members, changes)
    assert best, _refusal(prep, m)
    ords: tuple[int, ...] = ordinals([(row[0][2], row[0][3]) for row in best.values()])
    return {key: _Node(members=row[3], changes=row[4], ordinal=o, parent=row[1], pick=row[2])
            for (key, row), o in zip(best.items(), ords)}


def plan_line(*, layers: Sequence[Layer], fixed: Mapping[int, Sequence[Note]], metre: tuple[int, int],
              priced: bool, domain: int | None) -> LineSolve:
    """L over one segment of *layers* (G's, in time order) against the *fixed* notes in view, by part."""
    assert domain is None or domain >= 0, f"plan_line: D_d needs d >= 0, not {domain}"
    prep: Prepared = prepare(layers=layers, fixed=fixed, metre=metre)
    frontier: dict[Key, _Node] = {START: _Node(members=0, changes=0, ordinal=0, parent=None, pick=-1)}
    for m in range(len(layers)):
        frontier = _layer(prep, m, frontier, priced=priced, domain=domain)
    node: _Node | None = min(frontier.values(), key=lambda n: (n.members if priced else 0, n.changes, n.ordinal))
    best: _Node = node
    picks: list[int] = []
    while node is not None and node.parent is not None:
        picks.append(node.pick)
        node = node.parent
    picks.reverse()
    midis: tuple[int, ...] = tuple(prep.midis[m][pick] for m, pick in enumerate(picks))
    total: int = prep.constant + best.members
    assert_line(layers=layers, fixed=fixed, metre=metre, members=total,
                sounds=tuple(prep.sounds[m][pick] for m, pick in enumerate(picks)))
    told: Provenance = provenance(prep=prep, fixed=fixed, metre=metre, domain=domain, line=solved(
        prep=prep, picks=picks, midis=midis, members=total)) if priced else Provenance(cures=(), residuals=())
    return LineSolve(picks=tuple(picks), midis=midis, members=total, cures=told.cures, residuals=told.residuals,
                     departures=tuple(m for m, pick in enumerate(picks) if pick != layers[m].pick))


def count_line(*, layers: Sequence[Layer], fixed: Mapping[int, Sequence[Note]], metre: tuple[int, int],
               domain: int | None) -> tuple[LayerCount, ...]:
    """L's forward pass alone: per onset, the nodes reached and the admissible edges walked."""
    assert domain is None or domain >= 0, f"count_line: D_d needs d >= 0, not {domain}"
    prep: Prepared = prepare(layers=layers, fixed=fixed, metre=metre)
    keys: set[Key] = {START}
    counts: list[LayerCount] = []
    for m in range(len(layers)):
        memo: Memo = {}
        reached: list[Key] = [edge.key for key in keys for edge in edges(prep, m, key, domain=domain, memo=memo)]
        assert reached, _refusal(prep, m)
        counts.append(LayerCount(states=len(set(reached)), edges=len(reached)))
        keys = set(reached)
    return tuple(counts)
