"""The left hand's G3d.2 draws beside the grip plan (`docs/Tier3_Design/scarlatti_grips/design_g3d2.md` S2.2, S4.2),
split from `planner.grip_plan` (M008). Each on its own seeded stream, so no existing stream moves (A005):

- KEEP (salt 947): one uniform in [0, 1) per planned left-hand grip onset, in bar and index order, aligned with
  `GripPlan.lower` and `lower_u` -- the class chain's draw (the surface keeps the previous target's class when the
  uniform is below that class's persistence k_c).
"""
from __future__ import annotations

import random

_KEEP_SALT: int = 947


def keep_uniforms(*, lower: tuple[tuple[int, ...], ...], seed: int) -> tuple[tuple[float, ...], ...]:
    """One keep uniform per left-hand grip onset of *lower* (per piece bar, its gripped indices)."""
    rng: random.Random = random.Random(seed + _KEEP_SALT)
    return tuple(tuple(rng.random() for _k in g) for g in lower)
