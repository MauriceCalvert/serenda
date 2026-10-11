"""The TWO-TUNE draw's quantities (docs/Tier3_Design/scarlatti_two_tunes.md S5.1, S14): what a piece carries at least
-- his rates over its bars -- and each topic's SHAPE, every number the measured table's (`planner.two_tune_load`).
`planner.two_tune_plan` places the shapes.

- **Targets:** his 3/8 sonatas' pooled rates over a piece's bars, each rounded up -- topics (starts per bar), bars
  inside topics, restated topics (his share of topics restating a figure). At least his, never fewer (the operator,
  2026-10-11).
- **A shape:** a one-bar figure RESTATED (his statements sample at 2 or more) or one continuous run of his measured
  length, either lengthened to the bars its spacing needs to be heard as two tunes
  (`common.two_tune_separation.min_notes`); its rule weighted by the measured rows' counts, and the rule's choices, one
  measured row weighted by its count, among the rows that make a two-tune figure
  (`common.domain_two_tune.two_tune_faults`).
- **Shifts:** a restated topic's moves between statements, from his tune-aligned shift sample, never 0 twice running
  (a third note-for-note statement is the checker's literal_repeat ERROR).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from fractions import Fraction

from common.domain_two_tune import TWO_TUNE_ARPEGGIO, two_tune_faults
from common.two_tune_separation import min_notes

from planner.two_tune_load import PLAN_RULES, Row, TwoTuneTable

_STEPS_PER_CHORD_TONE: int = 2                       # an arpeggio's chord-tone distance as scale steps (a triad's 3rds)


@dataclass(frozen=True)
class Targets:
    """What a piece carries at least: topics, bars inside topics, restated topics (his rates over its bars)."""
    topics: int
    bars: int
    restated: int


@dataclass(frozen=True)
class Shape:
    """One topic as drawn: its rule and measured row, the bars its spacing needs, the bars drawn, whether restated."""
    rule: str
    row: Row
    need: int
    length: int
    restated: bool


def targets(*, table: TwoTuneTable, bars: int) -> Targets:
    """His 3/8 rates over a piece of *bars* bars, each rounded up: at least his, never fewer."""
    topics: int = math.ceil(Fraction(bars * table.starts, table.bars_total))
    restated: Fraction = Fraction(sum(1 for s in table.statements if s > 1), len(table.statements))
    return Targets(topics=topics, bars=math.ceil(Fraction(bars * table.topic_bars, table.bars_total)),
                   restated=math.ceil(topics * restated))


def _spacing(rule: str, row: Row) -> int:
    return abs(row[2]) * (_STEPS_PER_CHORD_TONE if rule == TWO_TUNE_ARPEGGIO else 1)


def _valid(table: TwoTuneTable, rule: str) -> tuple[list[Row], list[int]]:
    rows = [(r, n) for r, n in table.rules[rule] if not two_tune_faults(
        rule=rule, upper_first=r[0], cell=r[2], move=r[3], fixed_upper=r[1], degree=r[4])]
    assert rows, f"no measured {rule} row makes a two-tune figure; re-mine the two-tune table"
    return [r for r, _n in rows], [n for _r, n in rows]


def shifts(*, rng: random.Random, table: TwoTuneTable, count: int) -> list[int]:
    """*count* restatement shifts from the measured sample -- never 0 twice running: a third note-for-note statement
    is the checker's literal_repeat ERROR (Scarlatti's K33 says it three times; the checker forbids it)."""
    out: list[int] = []
    moving: list[int] = [s for s in table.shifts if s != 0]
    assert moving, "the two-tune table's shift sample holds no move: every restatement would be literal; re-mine it"
    for _k in range(count):
        out.append(rng.choice(moving if out and out[-1] == 0 else list(table.shifts)))
    return out


def draw_shape(*, rng: random.Random, table: TwoTuneTable, per_bar: int, restate: bool) -> Shape:
    """The next topic's rule, row and length (module docstring); *restate*: drawn from the restated part of his
    statements sample."""
    pool: list[int] = [s for s in table.statements if s > 1] if restate else list(table.statements)
    assert pool, "the two-tune table's statements sample holds no restated topic; re-mine it"
    statements, bars = rng.choice(pool), rng.choice(table.bars)
    weights: list[int] = [sum(n for _r, n in table.rules[r]) for r in PLAN_RULES]
    rule: str = rng.choices(PLAN_RULES, weights=weights, k=1)[0]
    rows, counts = _valid(table, rule)
    row: Row = rng.choices(rows, weights=counts, k=1)[0]
    need: int = math.ceil(min_notes(_spacing(rule, row)) / per_bar)  # lawcheck: L028 notes / notes-per-bar = bars, one unit (a count of notes)
    return Shape(rule=rule, row=row, need=need, length=max(statements if statements > 1 else bars, need),
                 restated=statements > 1)
