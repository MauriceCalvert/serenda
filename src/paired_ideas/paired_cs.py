# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The capriccio subject's COUNTERSUBJECT: a cell sequenced by step, then a run to a cadence degree.

docs/Tier3_Design/toccata/toccata_subject.md S2. The operator read BWV 911's fugue as two ideas in one voice, the
subject and then the countersubject (2026-10-08); the mined sequenced ideas (fugue_ideas.yaml `cells`) give the
cell's RHYTHM, how many STATEMENTS it makes and the STEP between them, and the RUN that follows (its values and the
degree it lands on). The cell's own intervals and the run's are drawn fresh from the heads' joins table, as the head's are
(`paired_head.join_of`). A draw that misses the run's degree or fails the single-line legality is drawn again,
`_TRIES` times, then refused (None).
"""
from __future__ import annotations

import random
from fractions import Fraction

from paired_ideas.paired_head import binary, join_of
from paired_ideas.paired_idea import Idea, degree_at, draw, legal
from paired_ideas.paired_rules import Cell, PairedRules

_TRIES: int = 400
_MIN_CELL_NOTES: int = 4     # a cell of fewer notes is a two-note alternation, not a figure (910/3, 914/4 B)


def cell_templates(rules: PairedRules, bar: Fraction) -> tuple[Cell, ...]:
    """The mined cells a countersubject can sequence: a figure of at least four notes on the binary grid (the head's,
    `paired_head.binary`) whose statement fills a whole division of the bar, so every statement starts on one beat."""
    found: tuple[Cell, ...] = tuple(c for c in rules.cells if len(c.values) >= _MIN_CELL_NOTES
                                    and binary(c.values + c.tail_values)
                                    and (bar / sum(c.values, Fraction(0))).denominator == 1)
    assert found, f"no mined toccata cell of {_MIN_CELL_NOTES}+ binary-grid notes divides a bar of {bar}"
    return found


def _walk(values: tuple[Fraction, ...], joins: dict[str, dict[int, int]], rng: random.Random) -> list[int]:
    """Intervals for a line of these values, each drawn from *joins* by what it joins."""
    return [draw(joins[join_of(values, i)], rng) for i in range(len(values) - 1)]


def _levels(cell: Cell, cell_steps: list[int], run: list[int], start: int) -> list[int]:
    """The statements (each the cell's drawn intervals, from start + k * step) and then the run."""
    levels: list[int] = []
    for k in range(cell.statements):
        base: int = start + sum(cell.steps[:k])
        levels.append(base)
        for interval in cell_steps:
            levels.append(levels[-1] + interval)
    for interval in run:
        levels.append(levels[-1] + interval)
    return levels


def compose_cs(cell: Cell, joins: dict[str, dict[int, int]], start: int, first_degree: int, key: str,
               metre: tuple[int, int], rng: random.Random) -> Idea | None:
    """The countersubject from level *start* (the line's first note being *first_degree* at level 0): *cell* stated
    and sequenced, then its run, ending on the run's mined degree, every interval drawn from *joins*; None when
    refused."""
    values: tuple[Fraction, ...] = cell.values * cell.statements + cell.tail_values
    for _ in range(_TRIES):
        cell_steps: list[int] = _walk(cell.values, joins, rng)
        # The run's intervals: from the cell's last note into the run, then between the run's notes (the run's last
        # note, the close, counting long).
        run: list[int] = _walk((cell.values[-1],) + cell.tail_values + (cell.tail_values[-1],), joins, rng) \
            if cell.tail_values else []
        levels: list[int] = _levels(cell, cell_steps, run, start)
        idea = Idea(levels=tuple(levels), values=values + (values[-1],) * (len(levels) - len(values)))
        if degree_at(first_degree, levels[-1]) == cell.tail_last_degree and legal(idea, first_degree, key, metre):
            return idea
    return None
