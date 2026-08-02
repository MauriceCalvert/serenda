"""Guards for the trajectory null.

The load-bearing fixture is `check_a_random_walk_has_no_trajectory`. A walk has small
steps and drifts slowly, so every smoothness measure and every plain-shuffle test
certifies it; the difference shuffle exists solely to reject it. If that check ever
passes trivially -- because the null was swapped for a weaker one, or SIGNIFICANT moved
-- this module is decoration and the next curve it certifies will be a walk.

The pairing matters as much as the null: `check_the_weak_null_certifies_the_walk` pins
the failure the module was built to avoid, so the difference between the two nulls is a
fact the suite asserts rather than a claim in a docstring.
"""
from __future__ import annotations

import random

import pytest

from analysis.series_null import (
    SEED,
    diff_shuffle,
    directions,
    full_shuffle,
    has_trajectory,
    turns,
    z_against,
)


def _rng() -> random.Random:
    return random.Random(SEED)


def _walk(*, seed: int = 11, n: int = 60) -> list[float]:
    rng = random.Random(seed)
    here, out = 0.0, []
    for _ in range(n):
        here += rng.choice((-1.0, 1.0))
        out.append(here)
    return out


def _arch(*, half: int = 12) -> list[float]:
    return [float(x) for x in list(range(half)) + list(range(half, 0, -1))]


# --------------------------------------------------------------- the null itself

def check_diff_shuffle_preserves_ends_and_steps() -> None:
    """The contract: only the ORDER of the moves may be destroyed."""
    xs = _walk()
    got = diff_shuffle(list(xs), _rng())
    assert got[0] == xs[0] and abs(got[-1] - xs[-1]) < 1e-9
    assert sorted(b - a for a, b in zip(got, got[1:])) == pytest.approx(
        sorted(b - a for a, b in zip(xs, xs[1:])))


def check_full_shuffle_preserves_the_multiset_only() -> None:
    xs = _arch()
    assert sorted(full_shuffle(list(xs), _rng())) == sorted(xs)


def check_repeats_neither_break_nor_extend_a_direction() -> None:
    """A held value is the same journey paused -- the detail that keeps a structural
    descent holding each pitch two bars from reading as directionless."""
    held = [12.0, 12.0, 11.0, 11.0, 10.0, 10.0, 9.0, 9.0]
    assert directions(held) == [-1, -1, -1]
    assert turns(held) == 0.0


# --------------------------------------------------------------- the verdicts

def check_an_arch_has_a_trajectory() -> None:
    """POSITIVE: one rise and one fall turns once where the shuffle turns constantly."""
    assert has_trajectory(_arch(), rng=_rng())


def check_a_random_walk_has_no_trajectory() -> None:
    """THE REJECT FIXTURE. Against its own difference shuffle a walk is indistinguishable
    from itself, which is correct -- it has no shape."""
    assert not has_trajectory(_walk(), rng=_rng())


def check_the_weak_null_certifies_the_walk() -> None:
    """The error this module exists to prevent, pinned as a fact.

    Judged against a FULL shuffle the same walk looks strongly ordered, because a plain
    shuffle destroys the small steps as well as the order. That is why the difference
    shuffle is not an optional refinement.
    """
    walk = _walk()
    weak = z_against(walk, statistic=turns, null=full_shuffle, rng=_rng())
    strong = z_against(walk, statistic=turns, null=diff_shuffle, rng=_rng())
    assert weak <= -2.0, f"the weak null was expected to certify the walk, got {weak}"
    assert strong > -2.0, f"the difference shuffle must reject it, got {strong}"


def check_iid_noise_has_no_trajectory() -> None:
    rng = random.Random(7)
    assert not has_trajectory([float(rng.randrange(0, 40)) for _ in range(60)],
                              rng=_rng())


def check_a_flat_series_yields_no_evidence() -> None:
    """A constant series has a degenerate null -- every shuffle is itself. It must
    report 0.0 rather than divide by zero or claim a trajectory."""
    assert z_against([5.0] * 20, statistic=turns, null=diff_shuffle, rng=_rng()) == 0.0
    assert not has_trajectory([5.0] * 20, rng=_rng())


def check_a_series_too_short_to_order_is_refused() -> None:
    with pytest.raises(AssertionError, match="carries no order"):
        z_against([1.0], statistic=turns, null=diff_shuffle, rng=_rng())


def check_the_verdict_is_reproducible() -> None:
    """Sampled, so a fixed seed must give a fixed answer run to run."""
    arch = _arch()
    assert (z_against(arch, statistic=turns, null=diff_shuffle, rng=_rng())
            == z_against(arch, statistic=turns, null=diff_shuffle, rng=_rng()))
