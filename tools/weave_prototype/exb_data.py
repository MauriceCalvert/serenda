"""Example B: the certified complex (4-voice, 3/4, C major, fugue-shaped)."""
from __future__ import annotations

from fractions import Fraction as F
from typing import Dict, Tuple

from pitch_model import C_MAJOR, Line, M34

S = Line(
    degrees=(1, 5, 4, 3, 1),
    durs=(F(1, 4), F(1, 8), F(1, 16), F(1, 16), F(1, 4)),
    pls=(0, 4, 3, 2, 0),
    name="S",
)

# CS lines found by the deterministic first-fit search in exb_probe1.py under
# the earlier gate (enumerated CS1 64 / CS2 432 / CS3 128; S-pair survivors
# 13 / 71 / 23; 3rd perm-stage tuple won with 24/24). The gate was then
# TIGHTENED (a bare fourth over the bass is no longer a 6/4: the sixth must
# sound), under which no tuple in the space reaches 24/24 and this complex
# certifies the LARGEST DEPLOYABLE SUBSET: 16/24 register orderings at T+0
# (all orderings except those placing CS2 directly above S with S in the
# bass region -- see exb_tables.level_perm_table for the exact lists), 12/24
# at T+4 (ficta CS1 n3 F->F#) and T+3 (ficta S n2 B->Bb), 3/24 at T-2.
# The piece deploys ONLY orderings from those certified lists (its full-
# complex bars: T-2 CS3/CS1/S/CS2 and CS1/S/CS3/CS2; T+3 S/CS1/CS3/CS2 and
# CS1/CS3/S/CS2; T+4 subsets of CS3/*/CS1/S with breaths), per the problem's
# S1 contract ("at least the register orderings the music deploys").
CS1 = Line(
    degrees=(3, 2, 1, 7, 6, 5),
    durs=(F(1, 8),) * 6,
    pls=(0, -1, -2, -3, -4, -5),
    name="CS1",
)
CS2 = Line(
    degrees=(3, 1, 3, 1),
    durs=(F(1, 8), F(1, 4), F(1, 4), F(1, 8)),
    pls=(0, -2, 0, -2),
    name="CS2",
)
CS3 = Line(
    degrees=(3, 5, 3),
    durs=(F(1, 4),) * 3,
    pls=(0, 2, 0),
    name="CS3",
)

LINES = {"S": S, "CS1": CS1, "CS2": CS2, "CS3": CS3}
KEY = C_MAJOR
METRE = M34

assert S.total == CS1.total == CS2.total == CS3.total == METRE.bar

# voice 0 = soprano, 1 = alto, 2 = tenor, 3 = bass
COMPASS: Dict[int, Tuple[int, int]] = {0: (57, 84), 1: (52, 81), 2: (45, 74), 3: (33, 67)}
BANDS: Dict[int, Tuple[int, int]] = {0: (60, 84), 1: (55, 79), 2: (48, 72), 3: (36, 64)}
CENTERS: Dict[int, int] = {0: 72, 1: 65, 2: 58, 3: 50}
