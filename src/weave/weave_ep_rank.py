"""Exact grouped ranking for the walking-bass forward pass."""

import numpy as np


def group_minima(group: np.ndarray, scores: np.ndarray, groups: int) -> np.ndarray:
    """First row at each group's lexicographic minimum, in group order."""
    rows = np.arange(len(group))
    minima = np.empty(groups, dtype=scores.dtype)
    for term in scores.T:
        keys, values = group[rows], term[rows]
        minima.fill(np.iinfo(scores.dtype).max)
        np.minimum.at(minima, keys, values)
        rows = rows[values == minima[keys]]
    _, first = np.unique(group[rows], return_index=True)
    return rows[first]
