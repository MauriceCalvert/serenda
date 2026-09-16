"""Weighted draws over mined counts for the line countersubject composer (sg_engaging_subjects_solution.md 4.7).

Every draw sorts its keys before it weighs them, so a draw is a pure function of the rng (A005): two tables that
list the same counts in a different order draw the same thing.
"""
import random
from typing import TypeVar

Key = TypeVar("Key")


def draw_one(rng: random.Random, weights: dict[Key, float]) -> Key:
    """One key, drawn by its weight among the positive-weight keys."""
    keys: list = sorted(k for k, w in weights.items() if w > 0)
    assert keys, f"nothing to draw: every weight is zero or absent in {weights!r}"
    return rng.choices(keys, weights=[weights[k] for k in keys])[0]


def ranked(rng: random.Random, weights: dict[Key, float]) -> list[Key]:
    """Every positive-weight key in a weighted order drawn without replacement: the first is a draw over all of
    them, the next a draw over the rest. The walk tries candidates in this order, so the likeliest is tried first
    but the order itself is drawn (D018), never a fixed ranking."""
    remaining: dict[Key, float] = {k: w for k, w in weights.items() if w > 0}
    order: list[Key] = []
    while remaining:
        key: Key = draw_one(rng, remaining)
        order.append(key)
        del remaining[key]
    return order
