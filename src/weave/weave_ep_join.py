# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Pass 2's PAIRWISE terms between consecutive bars' nodes, as packed matrices (docs/Tier3_Design/fortspinnung/
design_fortspinnung.md S8.14.3 pass 2, folds X4, Y8), each evaluated once per distinct key pair (``weave_ep_feats``):
- COST: per voice pair, the bar line's D013 parallel (the last common vertical into the first), W4 beat octave (the
  last beat into the first) and the metric class (the last beat or subdivision into the first) less an arrival D013
  or W4 already names -- the checker's own pitch predicates; R7 on each open beat the next node's first note does not
  resolve (``weave_run_admit.resolves``);
- PREFERENCES (Y8): the next run neither continuing, exchanging nor inverting the last (``kin_class`` 3), the landing's
  cell not the last run's shrink (S8.13.4), each part's join wider than an octave;
- RANK: the kin class, the join in semitones.
"""
from collections.abc import Callable, Hashable, Sequence
from dataclasses import dataclass

import numpy as np

from checker.piece_checker_beat_octaves import is_beat_octave_pair, is_metric_parallel_pair
from checker.piece_checker_parallels import is_parallel_perfect_pair
from common.domain import Note
from weave.weave_ep_feats import Feats, Head, Tail
from weave.weave_ep_nodes import Node
from weave.weave_ep_pack import place
from weave.weave_run_admit import resolves
from weave.weave_run_rank import kin_class
from weave.weave_run_window import RunSpec, bar_halves
from weave.weave_walk_frame import DIATONIC, Frame

_OCTAVE: int = 12
_UNRELATED: int = 3


def crossing(t: Tail, h: Head) -> int:
    """One voice pair's faults across the bar line (module docstring)."""
    a2, b2 = h
    if a2 is None or b2 is None:
        return 0
    a1, b1, al, bl, a_s, b_s = t
    d: bool = a1 is not None and b1 is not None and is_parallel_perfect_pair(a1, b1, a2, b2)
    w: bool = al is not None and bl is not None and is_beat_octave_pair(a1=al, b1=bl, a2=a2, b2=b2)
    m: bool = any(x is not None and y is not None and is_metric_parallel_pair(a1=x, b1=y, a2=a2, b2=b2)
                  for x, y in ((al, bl), (a_s, b_s)))
    return int(d) + int(w) + int(m and not (d or w))


Table = tuple[np.ndarray, np.ndarray, np.ndarray]      # left index per node, right index per node, the small table


def table(left: Sequence[Hashable], right: Sequence[Hashable], f: Callable[[Hashable, Hashable], int]) -> Table:
    """f over every pair of DISTINCT keys: (each left node's key index, each right node's, the table of f)."""
    lk: dict[Hashable, int] = {}
    rk: dict[Hashable, int] = {}
    li = np.array([lk.setdefault(x, len(lk)) for x in left], dtype=np.int64)
    ri = np.array([rk.setdefault(x, len(rk)) for x in right], dtype=np.int64)
    t: np.ndarray = np.array([[f(a, b) for b in rk] for a in lk], dtype=np.int64).reshape(len(lk), len(rk))
    return li, ri, t


def _r7(fr: Frame, opens: tuple, firsts: tuple) -> int:
    out: int = 0
    for i, pitch, t in opens:
        first = firsts[i]
        nxt = None if first is None else Note(pitch=first[0], onset=first[1], duration=fr.quaver, voice=0, degree=1)
        out += int(nxt is None or not resolves(fr, Note(pitch=pitch, onset=t, duration=fr.beat, voice=0, degree=1), nxt))
    return out


def _kin(fr: Frame, bar: int, prev: RunSpec, nxt: RunSpec | tuple) -> tuple[int, int]:
    """(rank class, preference breach) of *nxt* (a run's spec, or a landing's cell in landing bar *bar*) after the run
    *prev*."""
    if isinstance(nxt, RunSpec):
        k: int = kin_class(prev, nxt)
        return k, int(k == _UNRELATED)
    part, line, w, inv, level, _tone = nxt
    i: int = fr.run_parts.index(part)
    ks, k_run = bar_halves(fr, bar), bar_halves(fr, bar - 1)
    shrink: int = prev.level + fr.offsets[ks[0]] - fr.offsets[k_run[0]]
    same: bool = (line, w, inv) == (prev.lines[i], prev.window, prev.inv) and (
        (level - shrink) % DIATONIC == 0)  # lawcheck: L028 a level is a degree, mod 7
    return 0, int(not same)


@dataclass(frozen=True)
class Junction:
    """One bar line's pairwise terms: small tables of the first key (cost, preferences, kin -- packed), and each part's
    last and first pitch for the join (-1 where silent)."""
    tables: tuple[Table, ...]
    lasts: np.ndarray           # (N_left, parts)
    firsts: np.ndarray          # (N_right, parts)

    def keys(self, cols: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The packed pairwise terms of every left node into the right nodes *cols*: three (N_left, len(cols))."""
        k0: np.ndarray = sum(t[li[:, None], ri[cols][None, :]] for li, ri, t in self.tables)
        last, first = self.lasts[:, None, :], self.firsts[cols][None, :, :]
        leap: np.ndarray = np.where((last >= 0) & (first >= 0), np.abs(first - last), 0)
        k0 = k0 + ((leap > _OCTAVE).sum(axis=2) << place("prefs")[1])
        return k0, np.zeros_like(k0), leap.sum(axis=2) << place("join")[1]


def junction(fr: Frame, left: Sequence[Node], lf: Sequence[Feats], right: Sequence[Node], rf: Sequence[Feats]
             ) -> Junction:
    """The bar line's tables (module docstring); every term but the join lies in the first key."""
    cost, prefs, kin = place("cost")[1], place("prefs")[1], place("kin")[1]
    tables: list[Table] = [table([f.tails[p] for f in lf], [f.heads[p] for f in rf], lambda a, b: crossing(a, b) << cost)
                           for p in range(3)]
    tables.append(table([f.opens for f in lf], [f.firsts for f in rf], lambda o, h: _r7(fr, o, h) << cost))
    bar: int = right[0].bar
    specs: list[RunSpec] = [n.spec for n in left]
    nexts: list[RunSpec | tuple] = [n.spec if n.spec is not None else n.cell for n in right]
    tables.append(table(specs, nexts, lambda a, b: (_kin(fr, bar, a, b)[0] << kin) | (_kin(fr, bar, a, b)[1] << prefs)))
    lasts = np.array([[-1 if x is None else x for x in f.lasts] for f in lf], dtype=np.int64).reshape(len(lf), -1)
    firsts = np.array([[-1 if x is None else x[0] for x in f.firsts] for f in rf], dtype=np.int64).reshape(len(rf), -1)
    return Junction(tuple(tables), lasts, firsts)
