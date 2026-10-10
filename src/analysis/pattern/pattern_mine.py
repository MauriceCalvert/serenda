"""The CONTEXT MINER (W4-01 Part B): which conjunctions of one to three features (`analysis.pattern.pattern_context`)
make a chord much likelier -- or much rarer -- than the base rate of their population, found without naming them.

- ITEMS are (feature, value) pairs with at least `min_support` rows in the training set. Singles and pairs are counted
  at once by matrix products; triples extend the `beam` best pairs by one item of a third feature.
- SCORE: the Wilson bound of a conjunction's chord rate over the base rate -- the LOWER bound for a rule raising
  the rate (`up`), the UPPER bound for one lowering it (`down`) -- so a rule needs support to score.
- A rule must cover at least `min_sonatas` sonatas, and it is SUBSUMED (dropped) unless its score beats every
  proper sub-conjunction's in its direction by `margin`: a pair that only restates its stronger item is noise.
- VALIDATION is the caller's: `measure` re-counts a rule on held-out rows (other sonatas) and on a shuffled null.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from math import sqrt

import numpy as np

_Z: float = 1.96                   # the Wilson interval's 95% quantile


@dataclass(frozen=True)
class Rule:
    """A conjunction of (feature, value) items, its direction, and its counts on the rows it was mined on."""
    items: tuple[tuple[str, str], ...]
    up: bool
    n: int
    hits: int
    sonatas: int
    score: float


def wilson(hits: int, n: int) -> tuple[float, float]:
    """The 95% Wilson interval of a rate (0, 1 for no rows)."""
    if n == 0:
        return 0.0, 1.0
    p = hits / n
    centre, half = p + _Z * _Z / (2 * n), _Z * sqrt(p * (1 - p) / n + _Z * _Z / (4 * n * n))
    return (centre - half) / (1 + _Z * _Z / n), (centre + half) / (1 + _Z * _Z / n)


def _score(hits: int, n: int, base: float, up: bool) -> float:
    lo, hi = wilson(hits, n)
    return lo / base if up else base / max(hi, 1e-9)


def matrix(rows: list[dict[str, str]]) -> tuple[list[tuple[str, str]], np.ndarray]:
    """Every (feature, value) item of *rows* and the boolean matrix (rows x items), built once."""
    keys = sorted({(f, v) for r in rows for f, v in r.items()})
    col = {k: j for j, k in enumerate(keys)}
    x = np.zeros((len(rows), len(keys)), dtype=bool)
    for i, r in enumerate(rows):
        x[i, [col[kv] for kv in r.items()]] = True
    return keys, x


Counts = dict[tuple[int, ...], tuple[int, int]]


def _counts(*, names: list[tuple[str, str]], xm: np.ndarray, ym: np.ndarray, base: float, min_support: int,
            beam: int) -> Counts:
    """(rows, chords) of every single, every pair of two features, and every triple extending one of the `beam` best
    pairs in either direction by a third feature."""
    n2, h2 = xm.T @ xm, xm.T @ (xm * ym[:, None])
    found: Counts = {(i,): (int(n2[i, i]), int(h2[i, i])) for i in range(len(names))}
    for i, j in combinations(range(len(names)), 2):
        if names[i][0] != names[j][0] and n2[i, j] >= min_support:
            found[(i, j)] = (int(n2[i, j]), int(h2[i, j]))
    for up in (True, False):
        pairs = sorted((k for k in found if len(k) == 2), key=lambda k: -_score(*found[k][::-1], base, up))[:beam]
        for i, j in pairs:
            both = xm[:, i] & xm[:, j]
            nk, hk = both @ xm, (both * ym) @ xm
            for m in range(len(names)):
                key = tuple(sorted((i, j, m)))
                if len({names[q][0] for q in key}) == 3 and nk[m] >= min_support and key not in found:
                    found[key] = (int(nk[m]), int(hk[m]))
    return found


def mine(*, keys: list[tuple[str, str]], x: np.ndarray, y: np.ndarray, sonata: np.ndarray, mask: np.ndarray,
         min_support: int, min_sonatas: int, beam: int, margin: float) -> list[Rule]:
    """The rules mined on the masked rows (module docstring), best first in each direction; *keys*, *x* from
    `matrix`."""
    cols = np.flatnonzero(np.count_nonzero(x & mask[:, None], axis=0) >= min_support)
    names, xm, ym = [keys[c] for c in cols], x[mask][:, cols].astype(np.int64), y[mask].astype(np.int64)
    base: float = float(ym.mean())
    found = _counts(names=names, xm=xm, ym=ym, base=base, min_support=min_support, beam=beam)
    sm = sonata[mask]
    out: list[Rule] = []
    for up in (True, False):
        score = {k: _score(h, n, base, up) for k, (n, h) in found.items()}
        for k, (n, h) in found.items():
            subs = [s for r in range(1, len(k)) for s in combinations(k, r)]
            if score[k] <= 1 or any(score.get(s, 0.0) * (1 + margin) >= score[k] for s in subs):
                continue
            sonatas = len(np.unique(sm[np.all(xm[:, list(k)], axis=1)]))
            if sonatas >= min_sonatas:
                out.append(Rule(items=tuple(names[q] for q in k), up=up, n=n, hits=h, sonatas=sonatas,
                                score=score[k]))
    return sorted(out, key=lambda r: (not r.up, -r.score))


def covering(rule: Rule, keys: list[tuple[str, str]], x: np.ndarray) -> np.ndarray:
    """The rows *rule* covers."""
    return np.all(x[:, [keys.index(it) for it in rule.items]], axis=1)


def measure(rule: Rule, keys: list[tuple[str, str]], x: np.ndarray, y: np.ndarray, mask: np.ndarray,
            ) -> tuple[int, int, float]:
    """(rows, chords, lift over the masked base rate) of *rule* on the masked rows."""
    covers = mask & covering(rule, keys, x)
    n, hits = int(np.count_nonzero(covers)), int(np.count_nonzero(covers & y))
    base = float(y[mask].mean())
    return n, hits, (hits / n) / base if n and base else 0.0
