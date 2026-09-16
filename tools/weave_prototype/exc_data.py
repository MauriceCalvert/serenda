"""Example C: trio texture — 2 fast uppers + slow continuo bass, 6/8, A minor.

The deployment group is ASYMMETRIC (the point of Example C): the two uppers swap,
the bass stays the bass. Certified orderings: {S/CS1/CS2, CS1/S/CS2} + the
2-voice pairs (S+CS2, CS1+CS2) for one-upper-resting moments.
"""
from __future__ import annotations

from fractions import Fraction as F
from typing import Dict, Tuple

from pitch_model import A_MINOR, Line, M68

# fast upper subject: 3+3 grouping, leap-then-steps head, running second group
S = Line(
    degrees=(1, 3, 2, 1, 5, 4, 3, 2),
    durs=(F(1, 8), F(1, 16), F(1, 16), F(1, 8), F(1, 8), F(1, 16), F(1, 16), F(1, 8)),
    pls=(0, 2, 1, 0, 4, 3, 2, 1),
    name="S",
)
# fast upper countersubject: neighbor figure then a held dotted quarter (the trio
# "one moves while one holds" behaviour is built into the pair)
CS1 = Line(
    degrees=(3, 2, 3, 4, 5),
    durs=(F(1, 8), F(1, 16), F(1, 16), F(1, 8), F(3, 8)),
    pls=(0, -1, 0, 1, 2),
    name="CS1",
)
# slow continuo bass: dotted-quarter anchor + walking eighths
CS2 = Line(
    degrees=(1, 7, 1, 5),
    durs=(F(3, 8), F(1, 8), F(1, 8), F(1, 8)),
    pls=(0, -1, 0, -3),
    name="CS2",
)

assert S.total == CS1.total == CS2.total == M68.bar

LINES = {"S": S, "CS1": CS1, "CS2": CS2}
KEY = A_MINOR
METRE = M68

# voice 0 = upper A (high), 1 = upper B (lower), 2 = continuo bass
COMPASS: Dict[int, Tuple[int, int]] = {0: (57, 86), 1: (52, 81), 2: (33, 64)}
BANDS: Dict[int, Tuple[int, int]] = {0: (60, 84), 1: (55, 79), 2: (36, 62)}
CENTERS: Dict[int, int] = {0: 74, 1: 65, 2: 48}
