"""Stable-hash deterministic draws for the EXECUTOR (A005: determinism in the executor).

The renderer must be byte-reproducible per seed -- render-time RNG is sanctioned only for
humanisation (S001). A draw that must VARY (with the seed, across positions) without an RNG is a
stable hash of a token built from the drawing site's own coordinates: identical inputs -> identical
draw, every run. This is the one canonical home for the idiom; `episode.figure_select_geometry`
re-exports `unit_interval` and `counterpoint.diminish` shares it, so the md5 draw is defined once
(no duplicated hash across the two render-path consumers).

STREAMS (subject_quality_first.md addendum A8): a generator that consumes many draws per unit -- the
library sweep's subject i of a (home_key, opening_degree, seed) unit, its countersubject -- takes its own
`random.Random` from `stream_rng`, seeded by the same stable hash of the unit's ORDERED coordinates. Never
`hash()`: it is salted per process (PYTHONHASHSEED), so a stream seeded by it would differ between a sweep's
workers and between runs. V001: every coordinate, the seed included, varies the stream.
"""
from __future__ import annotations

import hashlib
import random
from typing import Sequence, TypeVar

_T = TypeVar("_T")

# A stream coordinate's type tag in its token field: a str and an int of the same text ("1" and 1) never share
# a field. bool is deliberately absent -- it is an int subclass, and True would otherwise alias 1.
_PART_TAGS: dict[type, str] = {str: "s", int: "i"}
_PART_JOIN: str = "|"


def _digest(token: str) -> bytes:
    """The md5 digest of *token*'s ASCII bytes: the one stable hash every draw here reads."""
    return hashlib.md5(token.encode("ascii")).digest()


def unit_interval(token: str) -> float:
    """Stable hash of *token* into [0, 1). Not RNG (A005): pure arithmetic on the token's
    bytes, identical every run. ASCII bytes (the tokens are integer/fraction coordinates)."""
    return int.from_bytes(_digest(token)[:8], "big") / 2 ** 64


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


def _field(part: str | int) -> str:
    """*part* as an unambiguous token field -- its type tag, its text's length, its text -- so ("C1", 5) and
    ("C", 15), or "1" and 1, never build one token."""
    assert type(part) in _PART_TAGS, (
        f"a stream part must be a str or an int (never a bool, a float or a container), got {part!r} of type "
        f"{type(part).__name__}; pass the coordinate itself (a key name, a degree, a seed, an ordinal)")
    text: str = str(part)
    assert text.isascii(), f"a stream part must be ASCII (the stable hash reads ASCII bytes), got {part!r}"
    return f"{_PART_TAGS[type(part)]}{len(text)}:{text}"


def stream_rng(*parts: str | int) -> random.Random:
    """A `random.Random` seeded deterministically from the ORDERED *parts* (A8): the stable hash of their
    unambiguous token, so equal parts give an equal stream in every process and run, and any changed or
    reordered part gives another. E.g. subject i of a sweep unit: stream_rng(home_key, opening_degree, seed, i);
    its countersubject: stream_rng(home_key, opening_degree, seed, "cs"). Never hash() (salted per process)."""
    assert parts, "a stream needs at least one coordinate to be seeded from"
    token: str = _PART_JOIN.join(_field(part) for part in parts)
    return random.Random(int.from_bytes(_digest(token), "big"))
