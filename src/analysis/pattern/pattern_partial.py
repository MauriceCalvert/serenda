"""FUZZY occurrences of a seed pattern by partial matching (Ukkonen, Lemstrom & Makinen 2003, P2): over the points of
`analysis.pattern.pattern_points`, every translation (time shift, level shift; the staff never translates) that maps
at least `theta` of the shape's points onto points of the dataset is an OCCURRENCE, its SIMILARITY the share of the
shape it matches. Each (shape point, dataset point) pair on one staff votes for the one translation joining them; a
translation's votes are the shape points it matches, each at most once (a dataset point is unique per tick, staff and
level). Onsets and levels are matched exactly: the fuzziness is which points are present, so a restatement that
changes, adds or drops notes still matches by what it keeps.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import ceil

import numpy as np

_SPAN: int = 1 << 10               # level shifts are encoded into [0, _SPAN)


@dataclass(frozen=True)
class Occurrence:
    """One fuzzy occurrence of seed *seed*: the start tick and level shift of its translation, each matched shape point
    with the dataset index it lands on, and the share of the shape matched."""
    seed: int
    tick: int
    shift: int
    pairs: tuple[tuple[int, int], ...]
    similarity: float


def occurrences(*, shape: np.ndarray, pts: np.ndarray, theta: float, seed: int) -> list[Occurrence]:
    """Every translation of *shape* (rows `(dt, staff, dlevel)` relative to its first point, staff absolute) matching
    at least `ceil(theta * len(shape))` of its points, in start-tick order."""
    assert 0.0 < theta <= 1.0 and len(shape) >= 1, f"theta {theta} must lie in (0, 1], the shape be non-empty"
    trans: list[np.ndarray] = []
    shape_j: list[np.ndarray] = []
    data_i: list[np.ndarray] = []
    for j, (dt, staff, dl) in enumerate(shape):
        idx = np.flatnonzero(pts[:, 1] == staff)
        trans.append((pts[idx, 0] - dt) * _SPAN + pts[idx, 2] - dl + _SPAN // 2)
        shape_j.append(np.full(len(idx), j))
        data_i.append(idx)
    t, js, ii = np.concatenate(trans), np.concatenate(shape_j), np.concatenate(data_i)
    values, counts = np.unique(t, return_counts=True)
    need: int = ceil(theta * len(shape))
    kept = values[counts >= need]
    mask = np.isin(t, kept)
    t, js, ii = t[mask], js[mask], ii[mask]
    order = np.lexsort((js, t))
    t, js, ii = t[order], js[order], ii[order]
    out: list[Occurrence] = []
    for lo, hi in zip(*_runs(t)):
        start, offset = divmod(int(t[lo]), _SPAN)
        out.append(Occurrence(seed=seed, tick=start, shift=offset - _SPAN // 2,
                              pairs=tuple((int(a), int(b)) for a, b in zip(js[lo:hi], ii[lo:hi])),
                              similarity=(hi - lo) / len(shape)))
    return sorted(out, key=lambda o: (o.tick, o.shift))


def _runs(sorted_codes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """[lo, hi) bounds of each run of equal codes."""
    if not len(sorted_codes):
        return np.array([], dtype=int), np.array([], dtype=int)
    cut = np.flatnonzero(np.diff(sorted_codes)) + 1
    return np.concatenate(([0], cut)), np.concatenate((cut, [len(sorted_codes)]))
