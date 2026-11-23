# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""PASS 1: the walk, an exact Viterbi over half bars, then its paths best-first (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.14.3, S8.14.9).

FORWARD: layer by layer over the walking half bars. A state is (content, CODE) -- the code six bits wide in principle,
three in fact: per spread law whether the content's half bar holds an event (where the next half bar shares the bar,
whether the bar does: the same bits, the half bar opening it). The first content is read by ``weave_ep_trans.first``;
every later layer by the batch, per seat: the pair terms (``weave_ep_pairs``) over every (previous content, content)
sharing it, the content-alone terms (``weave_ep_layer``), the spread charge from the predecessor's code, and the
lexicographic minimum per (content, code) -- the first in enumeration order on a tie. A state keeps its value and its
best predecessor.

PATHS: complete walks come BEST-FIRST (A* from the last layer: a partial walk's priority is its first state's exact
forward value plus the suffix's value, so complete walks pop in exact objective order), and each is tested for the
path-global hard law two contents cannot hold: no LITERAL REPEAT (``checker.repetition.find_loops``, hard mode) in
the foundation's line, its notes before the walk included. The first passing walk is the optimum of the lawful walks;
None where no walk exists (PLAN-EMPTY).
"""
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from weave.weave_ep_content import Content, contents, walking
from weave.weave_ep_layer import Layer, layer, words
from weave.weave_ep_pairs import pairs
from weave.weave_ep_sets import Sets
from weave.weave_ep_trans import WIDTH, Vec, first
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote

_LAWS: int = 3
_CHUNK: int = 32                # a seat's contents at a time (memory: the pair arrays are predecessors x contents)


@dataclass(frozen=True)
class States:
    content: np.ndarray         # (S,) the content's index in its layer
    code: np.ndarray            # (S,)
    value: np.ndarray           # (S, WIDTH) int64
    back: np.ndarray            # (S,) the best predecessor's index in the previous layer's states; -1 for the first


def closes(fr: Frame, k: int) -> bool:
    """Half bar *k* is its bar's last walked half."""
    return k == len(fr.halves) - 1 or fr.bar_index(fr.halves[k + 1]) != fr.bar_index(fr.halves[k])


def _first(fr: Frame, sets: Sets, cands: list[Content], own: Callable[[Content], int], before: list[BassNote],
           pitch: int) -> States:
    rows: list[tuple[int, int, Vec]] = []
    for i, c in enumerate(cands):
        got = first(fr, c, before, pitch)
        bits = sets.of(c)
        if got is None or any(not admit for admit, _c, _s in bits.values()):
            continue
        cost, prefs = own(c), 0
        for u, (admit, clean, spaced) in bits.items():
            if u != fr.bar_index(fr.halves[c.k]) or closes(fr, c.k):
                cost, prefs = cost + sets.bound(u, admit, clean), prefs + sets.unspaced(admit, spaced)
        code: int = sum(1 << law for law in range(_LAWS) if got[1].run.counts[law] > 0)
        rows.append((i, code, (got[0][0] + cost, got[0][1] + prefs) + got[0][2:]))
    return States(np.array([r[0] for r in rows], dtype=np.int64), np.array([r[1] for r in rows], dtype=np.int64),
                  np.array([r[2] for r in rows], dtype=np.int64).reshape(-1, WIDTH), np.full(len(rows), -1))


def column(fr: Frame, sets: Sets, prev: Layer, pst: States, cur: Layer, cs: np.ndarray
           ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Every (predecessor state, content of *cs*) of one seat: (rows, totals (R, C, WIDTH), codes (R, C), lawful)."""
    seat: int = int(cur.seat[cs[0]])
    reachable: np.ndarray = np.array([prev.cands[index].nxt == seat for index in pst.content], dtype=bool)
    rows: np.ndarray = np.flatnonzero(reachable)
    ps, local = np.unique(pst.content[rows], return_inverse=True)
    same: bool = fr.bar_index(fr.halves[cur.k - 1]) == fr.bar_index(fr.halves[cur.k])
    bar = sets.bars[fr.bar_index(fr.halves[cur.k])]
    le = [words(m, cur.bits.shape[2]) for m in bar.le] if same else []
    pr = pairs(fr, sets, prev, cur, ps, cs, le)
    n: np.ndarray = pr.counts[local] + cur.counts[cs][None, :, :]                      # (R, C, 3)
    adj: np.ndarray = ((pst.code[rows][:, None] >> np.arange(_LAWS)) & 1).astype(bool)[:, None, :]
    charge: np.ndarray = (adj & (n > 0)).sum(axis=2)
    charge += np.where(adj & same, n, np.maximum(n - 1, 0)).sum(axis=2)
    totals: np.ndarray = pst.value[rows][:, None, :] + pr.vec[local] + cur.local[cs][None, :, :]
    totals[..., 1] += charge
    codes: np.ndarray = ((n > 0) * (1 << np.arange(_LAWS))).sum(axis=2)
    return rows, totals, codes, pr.ok[local]


def _forward(fr: Frame, sets: Sets, prev: Layer, pst: States, cur: Layer) -> States:
    out_c, out_code, out_v, out_b = [], [], [], []
    for seat in dict.fromkeys(cur.seat.tolist()):
        group_cs: np.ndarray = np.nonzero(cur.seat == seat)[0]
        for lo in range(0, len(group_cs), _CHUNK):
            _keep(fr, sets, prev, pst, cur, group_cs[lo:lo + _CHUNK], (out_c, out_code, out_v, out_b))
    if not out_c:
        return States(np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros((0, WIDTH), np.int64), np.zeros(0, np.int64))
    return States(np.concatenate(out_c), np.concatenate(out_code), np.concatenate(out_v), np.concatenate(out_b))


def _keep(fr: Frame, sets: Sets, prev: Layer, pst: States, cur: Layer, cs: np.ndarray, out: tuple) -> None:
    """The best state per (content of *cs*, code), appended to *out*'s four lists."""
    out_c, out_code, out_v, out_b = out
    rows, totals, codes, ok = column(fr, sets, prev, pst, cur, cs)
    r_i, c_i = np.nonzero(ok)
    if not len(r_i):
        return
    group: np.ndarray = cs[c_i] * (1 << _LAWS) + codes[r_i, c_i]
    vals: np.ndarray = totals[r_i, c_i]
    order: np.ndarray = np.lexsort(tuple(vals[:, j] for j in range(WIDTH - 1, -1, -1)) + (group,))
    _g, firsts = np.unique(group[order], return_index=True)
    pick: np.ndarray = order[firsts]
    out_c.append(cs[c_i[pick]])
    out_code.append(codes[r_i[pick], c_i[pick]])
    out_v.append(vals[pick])
    out_b.append(rows[r_i[pick]])


def forward(fr: Frame, sets: Sets, own: Callable[[Content], int], before: list[BassNote], pitch: int
            ) -> list[tuple[Layer, States]]:
    """Every walking half bar's layer and states (module docstring); empty states where no walk reaches it."""
    ks: list[int] = walking(fr)
    out: list[tuple[Layer, States]] = []
    for j, k in enumerate(ks):
        alone: bool = closes(fr, k) and (j == 0 or fr.bar_index(fr.halves[k - 1]) != fr.bar_index(fr.halves[k]))
        cands = contents(fr, k, before, j == 0)
        if j:
            cands = [c for c in cands if sets.of(c)[fr.bar_index(fr.halves[k])][0]]
        lay: Layer = layer(fr, k, cands, sets, own, pitch, alone and j > 0)
        out.append((lay, _first(fr, sets, cands, own, before, pitch) if j == 0 else _forward(fr, sets, *out[-1], lay)))
        if not len(out[-1][1].content):
            break
    return out
