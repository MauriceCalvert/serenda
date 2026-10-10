# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""PASS 2: the uppers, an exact Viterbi over bars with the walk fixed (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.14.3, S8.14.9, S8.14.10).

Each bar's nodes are those every walk content of the bar admits (``weave_ep_sets``; pass 1 walked only where they
meet). A node's UNARY terms, EXACT: the faults the piece checker finds it adding to the walk's bar and the planned
context (every kind: a WARNING costs one; an ERROR refuses the node, which leaves the bar), its R7, Bob's doubled
leading tone (``weave_walk_against.doubled_leading``), Bob's grind (``weave_walk_struck``: an upper note struck with a
walk seat a second, seventh or ninth from it, S8.14.16), Bob's hollow downbeat (``weave_walk_hollow``, S4t), an upper note under the walk (``under_walk``, S4bb), SPACING at
each walk seat of the bar (a fourth below the node's lowest upper note there), its rank. Exact before the forward, not
lazily: a bound loose in the first term alone made
the best-first search enumerate every path the bound under-priced (S8.14.10). Pairwise: ``weave_ep_join``. The vector
is packed (``weave_ep_pack``). The complete paths best-first: ``weave_ep_upper_paths``.
"""
from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

from common.domain import Note
from weave.weave_ep_feats import Feats, feats
from weave.weave_ep_join import Junction, junction
from weave.weave_ep_nodes import Node, bar_span
from weave.weave_ep_pack import Packed, pack
from weave.weave_walk_against import doubled_leading
from weave.weave_walk_faults import any_hard, cost_of
from weave.weave_walk_frame import Frame
from weave.weave_walk_hollow import hollow_downbeats
from weave.weave_walk_struck import doubled_dissonance, struck_on_seats, under_walk

_FOURTH: int = 5
_PERCENT: int = 100
_BIG: int = 1 << 62
_CHUNK: int = 256               # the forward's columns at a time (memory: three (N, 256) arrays)


def unary(fr: Frame, node: Node, walk: Sequence[Note], context: Sequence[Note]) -> Packed | None:
    """*node*'s exact unary terms under the fixed *walk* and the planned *context* (module docstring), or None where
    the checker finds it adding a HARD fault."""
    lo, hi = (t.ticks for t in bar_span(fr, node.bar))
    mine: list[Note] = [n for n in walk if lo <= n.onset.ticks < hi]
    ctx: list[Note] = [n for n in list(walk) + list(context) if n.onset.ticks < hi and n.onset.ticks + n.duration.ticks > lo]
    ctx += [n for n in fr.before if n not in ctx] if node.bar == 0 else []
    ctx += list(fr.after) if node.bar == fr.ep.bars - 1 else []
    notes: list[Note] = list(node.notes)          # built once: the node's seating moved by its octaves
    faults = fr.reader.added(notes, ctx)
    if any_hard(faults):
        return None
    seats: list[Note] = [n for n in mine if n.onset.ticks in fr.half_set]
    lows = [min((u.pitch for u in notes if u.onset.ticks <= s.onset.ticks < u.onset.ticks + u.duration.ticks),
                default=None) for s in seats]
    terms: dict[str, int] = {"cost": cost_of(faults) + node.r7 + doubled_leading(fr, mine, notes)
                             + struck_on_seats(seats, notes) + hollow_downbeats(seats, notes, bar_start=lo)
                             + doubled_dissonance(mine, notes) + under_walk(mine, notes),
                             "prefs": sum(1 for s, low in zip(seats, lows) if low is not None and s.pitch > low - _FOURTH)}
    if node.spec is not None:
        new, plays, recent, material, inv, sustain, oblique, band, plan = node.rank
        terms |= {"mem_new": new, "mem_plays": plays, "mem_recent": recent + 1, "material": material, "inv": inv,
                  "sustain": _PERCENT + sustain, "oblique": _PERCENT + oblique, "band": band, "authored": plan}
    else:
        terms |= {"land_entering": node.rank[0], "land_move": node.rank[1]}
    return pack(terms)


@dataclass  # L022-exempt: one episode's uppers -- its bars and their values, local to it
class Uppers:
    fr: Frame
    nodes: list[list[Node]] = field(default_factory=list)          # per bar, the admitted nodes no HARD fault refuses
    feats: list[list[Feats]] = field(default_factory=list)
    own: list[np.ndarray] = field(default_factory=list)            # per bar (N, 3) int64: the exact unary
    fwd: list[np.ndarray] = field(default_factory=list)            # per bar (N, 3) int64: the best prefix
    joins: list[Junction | None] = field(default_factory=list)     # per bar, the bar line into it (None at bar 0)

    def column(self, u: int, cols: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The packed pairwise terms from bar u-1's nodes into bar u's nodes *cols*."""
        join = self.joins[u]
        assert join is not None, f"bar {u}: no bar line before the episode's first bar"
        return join.keys(cols)


def uppers(fr: Frame, walk: list[Note], nodes: list[list[Node]]) -> Uppers | None:
    """The forward pass (module docstring), or None where a bar keeps no node."""
    up = Uppers(fr)
    context: list[Note] = [n for n in fr.before if n.voice != fr.foundation]
    for u, ns in enumerate(nodes):
        read = [(n, unary(fr, n, walk, context)) for n in ns]
        kept = [(n, v) for n, v in read if v is not None]
        if not kept:
            return None
        up.nodes.append([n for n, _v in kept])
        up.feats.append([feats(fr, n, walk) for n, _v in kept])
        up.own.append(np.array([v for _n, v in kept], dtype=np.int64).reshape(-1, 3))
        if u == 0:
            up.joins.append(None)
            up.fwd.append(up.own[0].copy())
            continue
        up.joins.append(junction(fr, up.nodes[u - 1], up.feats[u - 1], up.nodes[u], up.feats[u]))
        best: list[np.ndarray] = []
        for lo in range(0, len(kept), _CHUNK):
            m = up.column(u, np.arange(lo, min(lo + _CHUNK, len(kept))))
            best.append(lexmin([up.fwd[u - 1][:, i:i + 1] + m[i] for i in range(3)])[0])
        up.fwd.append(np.concatenate(best).reshape(-1, 3) + up.own[u])
    return up


def lexmin(tot: Sequence[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    """Per column, the lexicographic minimum of the packed triples *tot* (each (N, M)) and its first row."""
    mask = np.ones(tot[0].shape, dtype=bool)
    for t in tot:
        masked = np.where(mask, t, _BIG)
        mask &= masked == masked.min(axis=0)
    arg = mask.argmax(axis=0)
    cols = np.arange(tot[0].shape[1])
    return np.stack([t[arg, cols] for t in tot], axis=1), arg
