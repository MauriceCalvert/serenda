"""Stable-hash deterministic draws for the EXECUTOR (A005: determinism in the executor).

The renderer must be byte-reproducible per seed -- render-time RNG is sanctioned only for
humanisation (S001). A draw that must VARY (with the seed, across positions) without an RNG is a
stable hash of a token built from the drawing site's own coordinates: identical inputs -> identical
draw, every run. This is the one canonical home for the idiom; `episode.figure_select_geometry`
re-exports `unit_interval` and `counterpoint.diminish` shares it, so the md5 draw is defined once
(no duplicated hash across the two render-path consumers).
"""
from __future__ import annotations

import hashlib
from typing import Sequence, TypeVar

_T = TypeVar("_T")


def unit_interval(token: str) -> float:
    """Stable hash of *token* into [0, 1). Not RNG (A005): pure arithmetic on the token's
    bytes, identical every run. ASCII bytes (the tokens are integer/fraction coordinates)."""
    digest: bytes = hashlib.md5(token.encode("ascii")).digest()
    return int.from_bytes(digest[:8], "big") / 2 ** 64


def weighted_choice(token: str, values: Sequence[_T], weights: Sequence[float]) -> _T:
    """The *values* element whose weight-proportional bucket contains `unit_interval(token)`.
    Deterministic in *token*. *weights* need not be normalised; their sum must be > 0."""
    assert len(values) == len(weights) and values, "values and weights must be equal, non-empty"
    total: float = sum(weights)
    assert total > 0, "weights sum to zero -- no bucket to land in"
    threshold: float = unit_interval(token) * total
    cumulative: float = 0.0
    for value, weight in zip(values, weights):
        cumulative += weight
        if threshold < cumulative:
            return value
    return values[-1]
