"""Example A: the given certified complex (3-voice, 4/4, A minor)."""
from __future__ import annotations

from fractions import Fraction as F
from typing import Dict, Tuple

from pitch_model import A_MINOR, Line, M44

S = Line(
    degrees=(5, 3, 1, 5, 3, 2, 1, 7),
    durs=(F(1, 4), F(3, 16), F(1, 16), F(1, 4), F(1, 16), F(1, 16), F(1, 16), F(1, 16)),
    pls=(0, 5, 3, 7, 5, 4, 3, 2),
    name="S",
)
CS1 = Line(
    degrees=(3, 4, 5, 6, 5, 4, 5),
    durs=(F(1, 8), F(1, 8), F(1, 4), F(1, 4), F(1, 16), F(1, 8), F(1, 16)),
    pls=(0, 1, 2, 3, 2, 1, 2),
    name="CS1",
)
CS2 = Line(
    degrees=(3, 7, 1, 2),
    durs=(F(1, 2), F(1, 4), F(1, 8), F(1, 8)),
    pls=(0, -3, -2, -1),
    name="CS2",
)

assert S.total == CS1.total == CS2.total == M44.bar

LINES = {"S": S, "CS1": CS1, "CS2": CS2}
KEY = A_MINOR
METRE = M44

# voice 0 = treble, 1 = inner, 2 = bass
COMPASS: Dict[int, Tuple[int, int]] = {0: (57, 84), 1: (50, 77), 2: (36, 67)}
BANDS: Dict[int, Tuple[int, int]] = {0: (60, 84), 1: (52, 76), 2: (38, 64)}
CENTERS: Dict[int, int] = {0: 71, 1: 64, 2: 52}
