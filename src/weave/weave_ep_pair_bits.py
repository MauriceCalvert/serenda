"""Batched admission, cost and spacing for the two halves that close an episode bar."""

import numpy as np

from weave.weave_ep_layer import Layer


def close_pairs(prev: Layer, cur: Layer, ps: np.ndarray, cs: np.ndarray, le: list[np.ndarray], vec: np.ndarray
           ) -> np.ndarray:
    """The bitsets' AND of a pair closing its bar: lawful where non-empty; the bound into *vec*'s cost, the spacing
    preference into its preferences."""
    left, left_index = np.unique(prev.bits[ps], axis=0, return_inverse=True)
    right, right_index = np.unique(cur.bits[cs], axis=0, return_inverse=True)
    both = left[:, None, :, :] & right[None, :, :, :]
    admit = both[..., 0, :]
    ok = (admit != 0).any(axis=2)
    pending = ok.copy()
    costs = np.full(ok.shape, len(le) + 1, dtype=np.int64)
    for value, word in enumerate(le):
        if not pending.any():
            break
        matching = (admit & word != 0).any(axis=2) & pending
        if not matching.any():
            continue
        clean = (admit[matching] & both[..., 1, :][matching] & word != 0).any(axis=1)
        costs[matching] = value + ~clean
        pending &= ~matching
    index = np.ix_(left_index, right_index)
    vec[..., 0] += costs[index]
    vec[..., 1] += ~((admit & both[..., 2, :]) != 0).any(axis=2)[index]
    return ok[index]
