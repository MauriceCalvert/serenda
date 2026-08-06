"""One RNG stream per axis (S6.3).

`random.Random(seed + salt)` -- plain integer addition, a fresh throwaway Random per
draw. That is the canonical construction in the tree (`formal_planner.py:197`).

One SHARED stream would mean adding an axis later re-rolls every existing draw and every
seed composes differently, which is why each axis carries its own salt.
"""
import random


def axis_rng(*, seed: int, salt: int) -> random.Random:
    """The stream for one axis at one piece seed."""
    return random.Random(seed + salt)
