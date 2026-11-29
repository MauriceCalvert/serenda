"""Exact SEED patterns by SIA / SIATEC and the Forth & Wiggins weighted cover (Meredith, Lemstrom & Wiggins 2002;
Forth & Wiggins 2009), over the points of `analysis.pattern.pattern_points` -- ported from `tools/research/toccata_siatec.py`
with the STAFF a coordinate that never translates: a pattern may span both staves, and one translation (time shift,
level shift) moves both.

1. SIA: every vector between two points of ONE staff (the later minus the earlier) groups the points it translates
   into the dataset -- a maximal translatable pattern (MTP); each MTP is cut where two of its points lie more than
   `gap` ticks apart, and a piece of at least `min_size` points is a candidate.
2. TEC: every translation of a candidate's shape lying wholly in the dataset: its occurrences.
3. Weights: compression ratio (points covered over |P| + |T| - 1, normalised by the piece's highest) times
   compactness (the best occurrence's points over every point in its bounding box), 0 under `COMPACT_MIN`.
4. Cover: repeatedly the pattern maximising weight x the share of still-uncovered points it covers, until that share
   falls under `cover_min`. These are the seeds the fuzzy matcher (`pattern_partial`) generalises.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

COMPACT_MIN: float = 0.25          # Forth & Wiggins' compactness floor
_SPAN: int = 1 << 10               # level offsets are encoded into [0, _SPAN)
_STAVES: int = 2


@dataclass(frozen=True)
class Seed:
    """A pattern: its shape (points relative to its first, as (dt, staff, dlevel)), the dataset index of each
    occurrence's first point, every covered dataset index, and its two weights."""
    shape: tuple[tuple[int, int, int], ...]
    starts: tuple[int, ...]
    covered: frozenset[int]
    compression: float
    compactness: float


def encode(pts: np.ndarray) -> np.ndarray:
    """One integer per point, order-preserving over (tick, staff, level)."""
    return (pts[:, 0] * _STAVES + pts[:, 1]) * _SPAN + pts[:, 2] + _SPAN // 2


def _vectors(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(encoded translation, origin index) for every ordered pair of points on one staff."""
    vecs: list[np.ndarray] = []
    orgs: list[np.ndarray] = []
    for staff in range(_STAVES):
        idx = np.flatnonzero(pts[:, 1] == staff)
        ii, jj = np.triu_indices(len(idx), k=1)
        vecs.append((pts[idx[jj], 0] - pts[idx[ii], 0]) * _SPAN + pts[idx[jj], 2] - pts[idx[ii], 2] + _SPAN // 2)
        orgs.append(idx[ii])
    return np.concatenate(vecs), np.concatenate(orgs)


def sia(pts: np.ndarray, *, min_size: int, gap: int) -> list[np.ndarray]:
    """Candidate patterns: each MTP's origin indices, cut at time gaps, pieces of at least *min_size* points."""
    vecs, origins = _vectors(pts)
    values, counts = np.unique(vecs, return_counts=True)
    keep = np.isin(vecs, values[counts >= min_size])
    vecs, origins = vecs[keep], origins[keep]
    order = np.lexsort((origins, vecs))
    vecs, origins = vecs[order], origins[order]
    found: list[np.ndarray] = []
    for group in np.split(origins, np.flatnonzero(np.diff(vecs)) + 1):
        cuts = np.flatnonzero(np.diff(pts[group, 0]) > gap) + 1
        found.extend(piece for piece in np.split(group, cuts) if len(piece) >= min_size)
    return found


def tec(shape: np.ndarray, pts: np.ndarray, keys: np.ndarray) -> np.ndarray:
    """Every dataset index i on the shape's first staff such that the shape translated to start at point i lies
    wholly in the dataset (*keys*: `encode(pts)`, sorted)."""
    ok = pts[:, 1] == shape[0, 1]
    for rel in shape[1:] - shape[0]:
        k = encode(pts + rel)
        pos = np.minimum(np.searchsorted(keys, k), len(keys) - 1)
        ok &= keys[pos] == k
    return np.flatnonzero(ok)


def _compactness(occ: np.ndarray, pts: np.ndarray) -> float:
    t0, t1, p0, p1 = occ[:, 0].min(), occ[:, 0].max(), occ[:, 2].min(), occ[:, 2].max()
    staves = np.isin(pts[:, 1], np.unique(occ[:, 1]))
    inside = staves & (pts[:, 0] >= t0) & (pts[:, 0] <= t1) & (pts[:, 2] >= p0) & (pts[:, 2] <= p1)
    return len(occ) / int(np.count_nonzero(inside))


def seeds(pts: np.ndarray, candidates: list[np.ndarray]) -> list[Seed]:
    """Each distinct candidate shape with at least two occurrences, weighted (module docstring 2-3)."""
    keys: np.ndarray = encode(pts)
    index_of: dict[int, int] = {int(k): i for i, k in enumerate(keys)}
    seen: set[tuple] = set()
    out: list[Seed] = []
    for cand in candidates:
        shape = pts[cand] - pts[cand[0]] * np.array([1, 0, 1])
        sig = tuple(map(tuple, shape.tolist()))
        if sig in seen:
            continue
        seen.add(sig)
        starts = tec(pts[cand], pts, keys)
        if len(starts) < 2:
            continue
        covered: set[int] = set()
        best: float = 0.0
        for s in starts:
            occ = shape + pts[s] * np.array([1, 0, 1])
            covered.update(index_of[int(k)] for k in encode(occ))
            best = max(best, _compactness(occ, pts))
        out.append(Seed(shape=sig, starts=tuple(int(s) for s in starts), covered=frozenset(covered),
                        compression=len(covered) / (len(sig) + len(starts) - 1), compactness=best))
    return out


def cover(found: list[Seed], *, n: int, cover_min: float) -> list[Seed]:
    """The greedy weighted cover (module docstring 4), in the order chosen."""
    top: float = max((s.compression for s in found), default=1.0)
    weight = {id(s): (s.compression / top) * (s.compactness if s.compactness >= COMPACT_MIN else 0.0) for s in found}
    covered: set[int] = set()
    chosen: list[Seed] = []
    while len(covered) < n:
        score, best = max(((weight[id(s)] * len(s.covered - covered) / (n - len(covered)), s) for s in found),
                          key=lambda t: t[0], default=(0.0, None))
        if best is None or score <= 0 or len(best.covered - covered) / (n - len(covered)) < cover_min:
            break
        chosen.append(best)
        covered |= best.covered
    return chosen
