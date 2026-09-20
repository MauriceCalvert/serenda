"""The pinned dial's gate: the upper strand realises the conjunctness it was pinned to.

Operator ruling 2026-09-20 -- the goal is compound melody, no more and no less -- pins
`conjunctness` at the conjunct end rather than drawing it. A pin that is only hit on average is not
a pin, so the checks here are about what a SINGLE piece realises, not about a long-run mean.

The one that carries the argument is `check_reading_the_class_off_the_pooled_sizes_would_miss_it`:
it runs the alternative the two-stage draw exists to rule out, and shows it landing at the pooled
histogram's own 0.327 whatever the dial says. A test that only checked the implemented path would
leave the reason for the design unrecorded.
"""
from __future__ import annotations

import random

import pytest

from composition_model.solo_line_conjunct import (draw_moves, realised, split_sizes, step_quota)
from composition_model.solo_line_slice import read_grammar
from theory.melodic_motion import STEP, coarse_class

_SLICE = "cello_prelude"
# The lengths a prelude's upper strand actually runs to: 42 to 101 bars at two to three windows a bar.
_MOVE_COUNTS = (40, 60, 80, 120, 240)
_SEEDS = range(20, 60)


@pytest.fixture(scope="module")
def surface() -> dict:
    return read_grammar(slice_name=_SLICE, name="surface.yaml")


@pytest.fixture(scope="module")
def sizes(surface) -> dict[int, int]:
    return {int(size): count
            for size, count in surface["family"]["move_size_histogram"]["value"].items()}


@pytest.fixture(scope="module")
def pinned(surface) -> float:
    return surface["per_piece"]["conjunctness"]["pinned"]["value"]


def _classes(moves: tuple[int, ...]) -> tuple[bool, ...]:
    return tuple(coarse_class(abs(move)) == STEP for move in moves)


# ------------------------------------------------------------------------------------------------
# the pin is realised, not approached

def check_every_piece_realises_the_pin_to_within_one_move(sizes, pinned) -> None:
    """A quota is exact where a coin is only unbiased: the error can never exceed one move."""
    for count in _MOVE_COUNTS:
        for seed in _SEEDS:
            moves = draw_moves(rng=random.Random(seed), sizes=sizes, target=pinned, moves=count)
            share = realised(classes=_classes(moves))
            assert abs(share - pinned) <= 1 / count, (
                f"{count} moves at seed {seed} realised {share:.3f} against the pinned {pinned}")


def check_the_quota_is_exactly_the_rounded_share(pinned) -> None:
    """The count is the pin; the shuffle only decides which moves they are."""
    for count in _MOVE_COUNTS:
        drawn = step_quota(rng=random.Random(1), target=pinned, moves=count)
        assert sum(drawn) == round(count * pinned)
        assert len(drawn) == count


def check_the_order_is_free_and_not_an_alternation(sizes, pinned) -> None:
    """A quota must not buy its exactness with a mechanical step-leap-step pattern.

    The guard is that runs OCCUR: a strict alternation would give every run length 1, and a uniform
    arrangement gives runs of two and more at a rate nothing here has to tune."""
    moves = draw_moves(rng=random.Random(7), sizes=sizes, target=pinned, moves=240)
    classes = _classes(moves)
    runs = sum(1 for a, b in zip(classes, classes[1:]) if a == b)
    assert runs > len(classes) / 5, (
        f"only {runs} of {len(classes) - 1} adjacent pairs share a class -- the order is alternating, "
        f"not shuffled")


def check_the_draw_is_deterministic_in_its_seed(sizes, pinned) -> None:
    first = draw_moves(rng=random.Random(11), sizes=sizes, target=pinned, moves=80)
    second = draw_moves(rng=random.Random(11), sizes=sizes, target=pinned, moves=80)
    assert first == second


# ------------------------------------------------------------------------------------------------
# what the two-stage draw is FOR

def check_reading_the_class_off_the_pooled_sizes_would_miss_it(sizes, pinned) -> None:
    """The alternative this design rules out, run so the reason stays on the record.

    Draw a size from the pooled histogram and take whatever class it happens to be -- which is what
    S22.7(4) alone amounts to -- and the realised conjunctness is the histogram's own step share,
    nowhere near the pin. It is BELOW the family's second-least-conjunct piece, because pooling
    weights by move count and the most conjunct prelude is the shortest."""
    rng = random.Random(3)
    drawn = rng.choices(list(sizes), weights=list(sizes.values()), k=4000)
    naive = sum(1 for size in drawn if coarse_class(size) == STEP) / len(drawn)
    assert abs(naive - 0.327) < 0.03, f"the pooled step share moved: {naive:.3f}"
    assert naive < pinned - 0.15, (
        f"reading the class off the pooled sizes gives {naive:.3f} against the pinned {pinned}; if "
        f"these were close the two-stage draw would be unnecessary")


def check_sizes_stay_inside_the_class_they_were_drawn_for(sizes, pinned) -> None:
    """A step is one or two semitones and a leap is not, on the mine's own boundary."""
    steps, leaps = split_sizes(sizes=sizes)
    assert set(steps) == {1, 2}, f"the family's step sizes are {sorted(steps)}"
    assert min(leaps) == 3, f"the family's smallest leap is {min(leaps)}"
    moves = draw_moves(rng=random.Random(5), sizes=sizes, target=pinned, moves=200)
    assert all(abs(move) in sizes for move in moves)
    assert {abs(m) for m in moves if coarse_class(abs(m)) == STEP} <= set(steps)


def check_both_directions_are_drawn(sizes, pinned) -> None:
    """No bias, because S22 measures none -- 1007's top runs 0.277 up against 0.301 down."""
    moves = draw_moves(rng=random.Random(9), sizes=sizes, target=pinned, moves=200)
    ups = sum(1 for move in moves if move > 0)
    assert 0.35 < ups / len(moves) < 0.65, f"{ups} of {len(moves)} moves go up"


# ------------------------------------------------------------------------------------------------
# what is refused

def check_a_histogram_with_no_leaps_is_refused() -> None:
    """Conjunctness has nothing to choose between if the family only ever stepped."""
    with pytest.raises(AssertionError, match="one side of the step/leap line"):
        split_sizes(sizes={1: 10, 2: 10})


def check_a_histogram_counting_non_moves_is_refused() -> None:
    """`hold` decides the windows that did not move; this module is asked only about the rest."""
    with pytest.raises(AssertionError, match="counts moves that moved"):
        split_sizes(sizes={0: 5, 1: 10, 4: 10})


def check_a_share_outside_zero_to_one_is_refused() -> None:
    with pytest.raises(AssertionError, match="conjunctness is a share"):
        step_quota(rng=random.Random(1), target=1.4, moves=10)


def check_a_piece_with_no_moves_realises_nothing_rather_than_dividing_by_zero(sizes, pinned) -> None:
    assert draw_moves(rng=random.Random(1), sizes=sizes, target=pinned, moves=0) == ()
    assert realised(classes=()) is None
