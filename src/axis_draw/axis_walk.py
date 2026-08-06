"""The curve walk: an AR(1) process about the drawn per-piece centre (S6.8).

**A curve is not a probability.** Flattening one into a per-bar coin is the i.i.d. null
the corpus has already killed: white noise predicts lag-1 -0.018 for register against a
measured +0.439. For a curve the planner draws the CENTRE and walks the trajectory.

Why a Gaussian innovation is not the fitted curve R4b forbids: R4b objects to laying a
parametric marginal over the per-PIECE rate distribution, which the hull blend and the
empirical CDF avoid. The innovation here is the noise term of an AUTHORED process whose
two parameters are both corpus measurements -- a corpus fact informing an authored
design, the sanctioned side of the standing refusal on learning structure from a corpus.
Resampling real bar-to-bar sequences instead would be fitting a generative model of
structure, which is refused.
"""
import math
import random


def walk_curve(*, rng: random.Random, centre: float, rho: float, sd: float, n: int,
               lo: float, hi: float) -> tuple[float, ...]:
    """`n` values, 0-based over the whole piece, so index 0 is bar 1 (S2.1).

    The innovation's scaling by `sqrt(1 - rho**2)` makes the walk's stationary sd equal
    *sd*, so the measured within-movement sd is reproduced rather than inflated.
    """
    assert 0.0 <= rho < 1.0, f"rho must be in [0, 1), got {rho}"
    assert sd > 0.0, f"sd must be positive, got {sd}"
    assert n >= 1, f"n must be at least 1, got {n}"
    assert lo <= centre <= hi, f"centre {centre} outside [{lo}, {hi}]"
    innovation: float = sd * math.sqrt(1.0 - rho * rho)
    out: list[float] = [centre]
    for i in range(1, n):
        nxt: float = centre + rho * (out[i - 1] - centre) + rng.gauss(0.0, innovation)
        out.append(min(hi, max(lo, nxt)))
    return tuple(out)
