# Moves are in DIATONIC STEPS (signed); a beat of k attacks makes k - 1 moves after its first note.

"""The FIGURE verbs of the constructed line countersubject (sg_engaging_subjects_solution.md 4.7 item 3).

The verbs are authored and closed -- the classes of the countersubject figure mine: two-step, two-leap,
two-octave, repeat, run, turn, arpeggio, mixed (single and hold make no move). Every parameter a verb takes is
DRAWN from the mine's counts: whether the first move continues or turns the move into the beat, how later moves
continue or turn, a leap's size, a mixed figure's order of steps and leaps. Each call returns the drawn moves and
their mirror, the one alternative the walk may try when the drawn direction will not fit the subject.
"""
import random
from itertools import product
from math import prod

from counterpoint.cs_build_draw import draw_one
from counterpoint.cs_build_table import FIGURES, LEAP_STEPS, CsFigureTable

_OCTAVE_STEPS: int = 7
# A two-note leap stops short of the octave: the octave leap is its own figure (two-octave).
_TWO_LEAP_STEPS: tuple[int, ...] = LEAP_STEPS[:-1]
# The mine's arpeggio moves 3 to 5 semitones: a third or a fourth.
_ARPEGGIO_STEPS: tuple[int, ...] = LEAP_STEPS[:2]
_TWO_NOTE: frozenset[str] = frozenset({"two-step", "two-leap", "two-octave"})
_STEP, _LEAP = "step", "leap"


def _shares(counts: dict[str, int]) -> dict[str, float]:
    total: int = sum(counts.values())
    return {k: n / total for k, n in counts.items()}


def _directions(*, first: int, moves: int, must_turn: bool, table: CsFigureTable,
                rng: random.Random) -> tuple[int, ...]:
    """*moves* directions from *first*, each later one weighted by the mine's continue/turn shares; *must_turn*
    keeps only the orders that reverse at least once."""
    share: dict[str, float] = _shares(table.note_turns)
    weights: dict[tuple[int, ...], float] = {}
    for rest in product((1, -1), repeat=moves - 1):
        order: tuple[int, ...] = (first, *rest)
        turns: int = sum(a != b for a, b in zip(order, order[1:]))
        if must_turn and not turns:
            continue
        weights[order] = share["turn"] ** turns * share["continue"] ** (moves - 1 - turns)
    return draw_one(rng, weights)


def _leap(*, sizes: tuple[int, ...], table: CsFigureTable, rng: random.Random) -> int:
    return draw_one(rng, {size: table.leap_sizes[size] for size in sizes})


def _mixed(*, first: int, moves: int, table: CsFigureTable, rng: random.Random) -> tuple[int, ...]:
    """At least one step and one leap, each move's kind by the mine's step/leap shares."""
    share: dict[str, float] = _shares({k: table.note_moves[k] for k in (_STEP, _LEAP)})
    kinds: tuple[str, ...] = draw_one(rng, {order: prod(share[k] for k in order)
                                            for order in product((_STEP, _LEAP), repeat=moves) if len(set(order)) > 1})
    directions: tuple[int, ...] = _directions(first=first, moves=moves, must_turn=False, table=table, rng=rng)
    return tuple(d * (1 if kind == _STEP else _leap(sizes=LEAP_STEPS, table=table, rng=rng))
                 for d, kind in zip(directions, kinds))


def _verb(*, figure: str, first: int, moves: int, table: CsFigureTable, rng: random.Random) -> tuple[int, ...]:
    assert figure in FIGURES, f"unknown countersubject figure {figure!r}; the mine's classes are {list(FIGURES)}"
    assert (figure in _TWO_NOTE) == (moves == 1) or figure == "repeat", (
        f"figure {figure!r} cannot make {moves} moves: the two-note figures make one, the others at least two")
    if figure == "two-step":
        return (first,)
    if figure == "two-leap":
        return (first * _leap(sizes=_TWO_LEAP_STEPS, table=table, rng=rng),)
    if figure == "two-octave":
        return (first * _OCTAVE_STEPS,)
    if figure == "repeat":
        return (0,) * moves
    if figure == "run":
        return (first,) * moves
    if figure == "turn":
        return _directions(first=first, moves=moves, must_turn=True, table=table, rng=rng)
    if figure == "arpeggio":
        return tuple(d * _leap(sizes=_ARPEGGIO_STEPS, table=table, rng=rng)
                     for d in _directions(first=first, moves=moves, must_turn=False, table=table, rng=rng))
    return _mixed(first=first, moves=moves, table=table, rng=rng)


def figure_moves(*, figure: str, attacks: int, incoming: int, table: CsFigureTable,
                 rng: random.Random) -> list[tuple[int, ...]]:
    """The moves after a beat's first note for *figure* over *attacks* notes: the drawn moves, then their mirror
    when it differs. *incoming* is the sign of the move into the beat's first note (0 when there is none)."""
    moves: int = attacks - 1
    if moves == 0:
        return [()]
    first: int = rng.choice((1, -1)) if incoming == 0 else (
        incoming if draw_one(rng, table.note_turns) == "continue" else -incoming)
    drawn: tuple[int, ...] = _verb(figure=figure, first=first, moves=moves, table=table, rng=rng)
    mirror: tuple[int, ...] = tuple(-m for m in drawn)
    return [drawn] if mirror == drawn else [drawn, mirror]
