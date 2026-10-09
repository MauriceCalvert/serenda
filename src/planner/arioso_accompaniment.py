"""The arioso's ACCOMPANIMENT (docs/Tier3_Design/toccata.md S6v): the inner line one inner part WALKS under the sigh.

Bach's ariosos move their accompanying parts at the half bar's second beat in half to two thirds of their half bars
(910/1 0.67, 913/1 0.62, 916/2 0.52, 911/1 0.51), mostly by a step or a repeat, a third now and then, rarely a leap. The
arioso's inner line is its sigh cell's mined one (`planner.chordal_heads`: the walker plays a cell's inner line). 916/2's
sigh cells carry one an inner part plays. 911/1's leaps a sixth and a seventh in turn in 16ths, so no inner part ever
walked it, and D/1010's and C/1000's ariosos held their inner parts in half notes throughout (0.09 at the beat).

- **An inner line plays** where it moves after the strike and every move is `_INNER_MOVE` or less (a major third).
- **The pool**: the vocabulary's Adagio cells at the sigh's speed whose inner lines play -- Bach's accompaniment, 17 lines
  by 23 counts (`t2.yaml`): a re-strike at the beat the commonest, then a step down there, then steps and turns.
- **Where the sigh's own inner line does not play**, each stretch draws one from the pool by Bach's counts, never the
  stretch before's, on its own stream (`_SALT`): the stretch plan's draws are untouched. Where it plays, nothing is
  drawn, and the arioso is as before.

A pure function of the draw (A005).
"""
from __future__ import annotations

import random
from fractions import Fraction

from planner.cell_rows import CellRow, Line

_SALT: int = 0xA220                         # the accompaniment's stream (the arioso's plan is 0xA210)
_INNER_MOVE: int = 4                        # an inner part's line moves a major third at most


def plays(line: Line) -> bool:
    """Whether *line* is one an inner part plays (module docstring)."""
    moves = [s for o, s in zip(line.onsets, line.steps) if o > 0]
    return bool(moves) and all(abs(s) <= _INNER_MOVE for s in moves)


def pool(cells: tuple[CellRow, ...], *, speed: Fraction) -> tuple[tuple[Line, int], ...]:
    """The vocabulary's playable inner lines at *speed*, each with its count, in a fixed order."""
    counts: dict[Line, int] = {}
    for c in cells:
        if c.speed == speed and plays(c.inner):
            counts[c.inner] = counts.get(c.inner, 0) + c.count
    return tuple(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].onsets, kv[0].steps)))


def accompaniments(sigh: CellRow, *, cells: tuple[CellRow, ...], stretches: int, seed: int) -> tuple[Line | None, ...]:
    """Each stretch's inner line: None throughout where the sigh's own plays, else one drawn a stretch (module
    docstring)."""
    if plays(sigh.inner):
        return (None,) * stretches
    lines = pool(cells, speed=sigh.speed)
    assert len(lines) >= 2, (
        f"the arioso's sigh carries no inner line an inner part plays ({sigh.inner}), and the vocabulary holds "
        f"{len(lines)} at {sigh.speed}: two or more renew it (module docstring)")
    rng = random.Random(seed + _SALT)
    out: list[Line | None] = []
    for _ in range(stretches):
        choice = [(line, n) for line, n in lines if line != (out[-1] if out else None)]
        out.append(rng.choices([line for line, _n in choice], weights=[n for _line, n in choice])[0])
    return tuple(out)
