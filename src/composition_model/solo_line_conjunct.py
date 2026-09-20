"""Draw the upper strand's moves so the line reads as a COMPOUND MELODY (R10 S4, the pinned dial).

Operator ruling 2026-09-20: the goal for this genre is compound melody, no more and no less, and
`conjunctness` -- the share of the top's moves that are STEPS rather than leaps -- is pinned at the
conjunct end rather than drawn (`data/grammars/cello_prelude/surface.yaml`). This is where the pin
becomes notes.

WHY CONJUNCTNESS AND SIZE ARE DRAWN SEPARATELY. S22.2 found the two behave oppositely across the
family: the SIZE of a move pools (3.29 to 4.78 semitones, 1.45x) while the share that are steps does
not (0.112 to 0.521, 4.65x). So the size comes from the family's pooled histogram and the class comes
from the pinned dial. Drawing a size first and reading its class off afterwards would hand the class
back to the pooled histogram -- which is the hole S22.7 left, and the reason a generator built to it
gives every piece the family's average conjunctness whatever the dial says.

WHY THE WHOLE SEQUENCE AT ONCE, AND NOT A DRAW PER MOVE. A per-move coin at the target realises it
only on average, and a prelude has perhaps forty to eighty top moves: two standard deviations is 0.39
to 0.65, and 0.39 is under the family's second-least-conjunct piece. The piece would miss the
character the pin exists to guarantee. The alternative usually reached for -- nudge the coin by how
far the run has drifted -- buys the guarantee with an invented control law AND an unmeasured claim:
that a step makes a leap likelier next. Nothing in S22 measures run structure in this sequence.

So the class sequence is drawn as a fixed QUOTA in a shuffled order: exactly `round(n * target)` of
the moves are steps, and which ones is uniform. That is the same move the operator's length ruling
made -- compute the support and draw from it, rather than draw blind and reject -- applied one level
down. It assumes no autocorrelation beyond the count, and the count is the pin.

WHY THE STRAND AND NOT THE LINE. What moves here is the top of a figure window against the top of the
one before it -- the upper of the two register strands, not a voice. Register continuity was tested as
a voice separator and refused (S20/M4), so nothing here claims the strands ARE two melodies: it makes
the upper one move the way Bach's upper one moves, which is the measurable half of a listener hearing
two.

Nothing calls this yet. The five surface readers it belongs beside sit in the path S21 half-rewrote
and S5 finishes, and wiring it before that would change two coupled things at once.
"""
from __future__ import annotations

import random

from theory.melodic_motion import STEP, coarse_class

# A move of no semitones is not a move: `hold` decides those, and this module is asked only about the
# windows in which the strand moved at all.
_NO_MOVE = 0
# The two directions, drawn evenly: S22 measures no bias (BWV 1007's top runs 0.277 up against 0.301
# down), and a bias nobody measured is a bias nobody can defend.
_DIRECTIONS = (1, -1)


def split_sizes(*, sizes: dict[int, int]) -> tuple[dict[int, int], dict[int, int]]:
    """The family's pooled move-size histogram, cut into the step sizes and the leap sizes.

    The cut is `theory.melodic_motion`'s own, never a second boundary: a size is a step or a leap
    because the vocabulary the mine published its counts under says so."""
    assert sizes and all(size > _NO_MOVE and count > 0 for size, count in sizes.items()), (
        f"a move-size histogram counts moves that moved, got {sizes}")
    steps = {size: count for size, count in sizes.items() if coarse_class(size) == STEP}
    leaps = {size: count for size, count in sizes.items() if coarse_class(size) != STEP}
    assert steps and leaps, (
        f"the family's sizes {sorted(sizes)} fall on one side of the step/leap line, so conjunctness "
        f"has nothing to choose between")
    return steps, leaps


def step_quota(*, rng: random.Random, target: float, moves: int) -> tuple[bool, ...]:
    """Which of `moves` moves are steps: exactly the pinned share of them, in a uniform order.

    The share is realised, not approached. `round` is what makes it exact at this length rather than
    in expectation, and the shuffle is what keeps the order free -- runs of steps occur at the rate a
    uniform arrangement produces them, which is the only rate the family can be said to support."""
    assert 0.0 <= target <= 1.0, f"conjunctness is a share, got {target}"
    assert moves >= 0, f"a strand cannot make {moves} moves"
    steps = round(moves * target)
    drawn = [True] * steps + [False] * (moves - steps)
    rng.shuffle(drawn)
    return tuple(drawn)


def realised(*, classes: tuple[bool, ...]) -> float | None:
    """The conjunctness a drawn sequence actually has -- what a gate reads back, not a draw."""
    return sum(classes) / len(classes) if classes else None


def draw_moves(*, rng: random.Random, sizes: dict[int, int], target: float,
               moves: int) -> tuple[int, ...]:
    """The upper strand's moves for one piece, in semitones and signed: class pinned, size the family's."""
    steps, leaps = split_sizes(sizes=sizes)
    out: list[int] = []
    for is_step in step_quota(rng=rng, target=target, moves=moves):
        pool = steps if is_step else leaps
        size = rng.choices(list(pool), weights=list(pool.values()))[0]
        out.append(size * rng.choice(_DIRECTIONS))
    return tuple(out)
