"""The solo line's weighted DRAW: one option in proportion to its weight.

Every layer of the Form draws the same way -- the walk takes the next state, the bass the next anchor, the
line the next move and the seating it takes -- so the three lines that do it live here once (A007). The
caller owns the OPTIONS and their weights, and asserts for itself that there are any: this is the draw, not
the grammar. A weightless option list (every weight 0) takes the last option, which is what the walk's and
the bass's own inline loops did before this module existed.
"""
from __future__ import annotations

from collections.abc import Sequence
from typing import TypeVar

from rng import RngSource

_T = TypeVar("_T")


def pick(*, options: Sequence[tuple[float, _T]], rng: RngSource) -> _T:
    """One of `options` (weight, value), drawn in proportion to its weight."""
    found = rng.random() * sum(weight for weight, _value in options)
    for weight, value in options:
        found -= weight
        if found < 0:
            return value
    return options[-1][1]
