"""Does a series have a TRAJECTORY, or is it a walk that merely looks smooth?

The question comes up wherever the project plans a curve and then wants to know whether
the realised notes carry it -- tension arcs, density curves, and above all the per-bar
REGISTER TRAJECTORY that #0207/#0229/#0244/#0246 all wait on. That thread already records
a route which "measured clean" and was then rejected by Bob for having no foundation,
which is exactly the failure this module exists to prevent.

The trap is that the obvious tests do not work. Mean absolute first-difference, or any
statistic judged against a PLAIN shuffle, passes a random walk: a walk has small steps
and drifts slowly, so it looks smooth and looks autocorrelated. Certifying a walk as a
shaped curve is the error, and it is easy to make.

The null that works keeps the walk and destroys only the SHAPE:

    full_shuffle   same values, no order at all -- the right null for "are these moves
                   arranged more line-like than they had to be"
    diff_shuffle   same FIRST value, same LAST value, same multiset of moves, and only
                   the order they are spent in destroyed. The same walk taking the same
                   steps with its trajectory removed.

Against `diff_shuffle` a random walk is its own null and scores ~0, which is correct,
because it has no shape. An arch turns once where the shuffle turns constantly.

`turns` ships with it because it is the statistic the difference shuffle exists to
serve; any other statistic plugs into `z_against` unchanged.

THIS IS A FLOOR, NOT AN ORACLE. It reports whether a curve goes somewhere. It says
nothing about whether the music is good -- a series can score cleanly here and still be
rejected by the ear, and that has already happened on this branch.

Sampled, so the SEED is fixed and a verdict does not move between runs. That is
reproducibility, not A005: analysis is downstream of nothing.
"""
from __future__ import annotations

import random
import statistics
from typing import Callable, Sequence

TRIALS = 400            # null samples per statistic
SEED = 20260801         # fixed: a verdict must not move between runs
SIGNIFICANT = 2.0       # |z| at which a claim is worth making
_FLOOR = 1e-9           # guards a degenerate null with zero spread

Series = Sequence[float]
Statistic = Callable[[list[float]], float]
Null = Callable[[list[float], random.Random], list[float]]


def directions(xs: Series) -> list[int]:
    """The sign of each move, with repeats REMOVED rather than counted as a direction.

    Removing them is what keeps the statistics musical. A structural descent that holds
    each pitch for two bars -- BWV 847/1 does this for thirteen -- reads as thirteen runs
    of length one if a repeat BREAKS the run. Holding a pitch is the same journey, paused.
    """
    return [s for s in ((b > a) - (b < a) for a, b in zip(xs, xs[1:])) if s]


def turns(xs: Series) -> float:
    """Direction reversals. An arch turns once; a walk turns constantly."""
    signs = directions(xs)
    return float(sum(1 for a, b in zip(signs, signs[1:]) if a != b))


def full_shuffle(xs: list[float], rng: random.Random) -> list[float]:
    """Same values, no order."""
    out = list(xs)
    rng.shuffle(out)
    return out


def diff_shuffle(xs: list[float], rng: random.Random) -> list[float]:
    """Same start, same end, same moves -- only the order they are spent in is lost."""
    steps = [b - a for a, b in zip(xs, xs[1:])]
    rng.shuffle(steps)
    out = [xs[0]]
    for step in steps:
        out.append(out[-1] + step)
    return out


def z_against(xs: Series, *, statistic: Statistic, null: Null,
              rng: random.Random | None = None) -> float:
    """How far the real series sits from its own null, in null standard deviations.

    Negative on `turns` + `diff_shuffle` means FEWER reversals than the same steps taken
    in a random order -- i.e. a trajectory. A degenerate null (every sample identical)
    yields 0.0 rather than a division blow-up: a series whose null cannot vary carries no
    evidence either way, and saying so is the honest answer.
    """
    values = list(xs)
    assert len(values) > 1, (
        f"z_against: a series of {len(values)} carries no order to test; pass at least 2")
    draw = rng if rng is not None else random.Random(SEED)
    sample = [statistic(null(values, draw)) for _ in range(TRIALS)]
    spread = statistics.pstdev(sample) or _FLOOR
    return (statistic(values) - statistics.fmean(sample)) / spread


def has_trajectory(xs: Series, *, rng: random.Random | None = None) -> bool:
    """The headline test: significantly fewer reversals than a walk with the same steps."""
    return z_against(xs, statistic=turns, null=diff_shuffle, rng=rng) <= -SIGNIFICANT
