"""The KINDS of an Adagio body's idea (docs/Tier3_Design/toccata.md S6k.5, S6n; the operator, 2026-10-07: *"rhythm should
speed up and slow down at each idea (a slow for a few bars, faster for a few, a few sudden unexpected heavy chords, a
light sprint, and so on)"*, *"the most important thing is variety"*, *"some sections should be ferociously difficult to
play"*; then, on the `_t2l` renders, *"a capriccio can have the odd slow passage but the majority must be intense,
intricate counterpoint"*, *"intricate is the key idea"*, *"hard to play"*).

Each kind fills its half bars with cells at its own SPEED (`CellRow.speed`, the figured line's commonest gap):
- COUNTER: the fast sections' counterpoint (S6n): half bars of Bach's 4/4 IMIT, FUGUE and CONCERTO sections where two
  or more lines carry a figure at once, at the sixteenth;
- SLOW: Bach's Adagio cells at the eighth;
- FIGURE: his Adagio cells at the sixteenth;
- RUN: his Adagio cells at the 32nd (910/1, 911/1), one line running;
- RACE: a RUN cell with the other outer line running too, its steps negated -- both hands at the 32nd in contrary
  motion, the ferocious kind (his ask; the hand-reach check is the floor);
- RECIT: 903/1's Recitativ half bars (S6l): a declamatory line over its held chord, a fresh cell every half bar; its
  speed FREE (`None`), unlike every measured speed;
- HEAVY: `HEAVY_CELL`, chords struck on each beat and DETACHED -- the upper parts sound an eighth and fall silent while
  the bass sustains, one bar at most: his *"lighter, less plodding"* (S6k.6) on the block of quarter chords he heard
  plod in D/1004 `_t2k`.

**The draw** (`draw_kind`, S6n): at another SPEED than the idea before (Bach changes speed between stretches in
0.80-0.93, S6k.1 rule 1), and none of the last `_RECENT` kinds -- COUNTER excepted, the body's matter; a SEDATE kind
(SLOW, HEAVY, RECIT) at most `_SEDATE_MAX` times a body (*"the odd slow passage"*); COUNTER weighs `_COUNTER_WEIGHT`,
every other kind one; a kind with no cell at its speed is never drawn. COUNTER runs `_COUNTER_BARS` (a fugal stretch
takes room), HEAVY `_HEAVY_BARS`, SLOW and RECIT `_SLOW_BARS`, the sprints between (FIGURE, RUN, RACE) `_SPRINT_BARS`.
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

from planner.cell_rows import CellRow, Line

COUNTER: str = "counter"
SLOW: str = "slow"
FIGURE: str = "figure"
RUN: str = "run"
RACE: str = "race"
HEAVY: str = "heavy"
RECIT: str = "recit"
KINDS: tuple[str, ...] = (COUNTER, SLOW, FIGURE, RUN, RACE, HEAVY, RECIT)
SEDATE: frozenset[str] = frozenset({SLOW, HEAVY, RECIT})
_QUARTER: Fraction = Fraction(1, 4)
SPEEDS: dict[str, Fraction | None] = {COUNTER: Fraction(1, 16), SLOW: Fraction(1, 8), FIGURE: Fraction(1, 16),
                                      RUN: Fraction(1, 32), RACE: Fraction(1, 32), HEAVY: _QUARTER, RECIT: None}
_EIGHTH: Fraction = Fraction(1, 8)
_STRUCK: Line = Line((Fraction(0), _QUARTER), (0, 0))
HEAVY_CELL: CellRow = CellRow(top=_STRUCK, bass=Line((Fraction(0),), (0,)), inner=_STRUCK, count=1,
                              works=("S6k heavy",), detached=_EIGHTH)
_RECENT: int = 2                # an idea's kind is none of this many before it (COUNTER excepted)
_SEDATE_MAX: int = 1            # his "the odd slow passage": one sedate idea a body
_COUNTER_WEIGHT: int = 6        # his "the majority must be intense, intricate counterpoint"
_COUNTER_BARS: tuple[int, ...] = (2, 3)  # a fugal stretch takes room
_SLOW_BARS: tuple[int, ...] = (1, 2)      # the one slow passage (SLOW, RECIT): Bach's 1-2 (S6k.1 rule 2)
_SPRINT_BARS: tuple[int, ...] = (1,)     # FIGURE, RUN, RACE: a sprint between counterpoint stretches
_HEAVY_BARS: tuple[int, ...] = (1,)      # struck chords interject, never settle (S6k.6)


def raced(cell: CellRow) -> CellRow:
    """RACE: *cell*'s running line in BOTH outer parts, the other's steps negated (contrary motion)."""
    if cell.figured == "bass":
        return replace(cell, top=Line(cell.bass.onsets, tuple(-s for s in cell.bass.steps)))
    return replace(cell, bass=Line(cell.top.onsets, tuple(-s for s in cell.top.steps)))


def kind_cells(cells: tuple[CellRow, ...], kind: str, *, recit: tuple[CellRow, ...] = (),
               fast: tuple[CellRow, ...] = ()) -> tuple[CellRow, ...]:
    """The cells for *kind* (module docstring): Bach's Adagio *cells* at its speed, the Recitativ's *recit*, or the
    fast sections' *fast* at COUNTER's speed; empty where there are none."""
    if kind == HEAVY:
        return (HEAVY_CELL,)
    if kind == RECIT:
        return recit
    if kind == COUNTER:
        return tuple(c for c in fast if c.speed == SPEEDS[COUNTER])
    pool = tuple(c for c in cells if c.speed == SPEEDS[RUN if kind == RACE else kind])
    return tuple(raced(c) for c in pool) if kind == RACE else pool


def draw_kind(*, cells: tuple[CellRow, ...], recit: tuple[CellRow, ...], fast: tuple[CellRow, ...],
              before: tuple[str, ...], rng: random.Random) -> str:
    """The next idea's kind after the kinds *before* (module docstring)."""
    recent = set(before[-_RECENT:]) - {COUNTER}
    sedate: int = sum(1 for k in before if k in SEDATE)
    pool = [k for k in KINDS if k not in recent and kind_cells(cells, k, recit=recit, fast=fast)
            and (not before or SPEEDS[k] != SPEEDS[before[-1]]) and (k not in SEDATE or sedate < _SEDATE_MAX)]
    assert pool, f"no idea kind is drawable after {list(before[-_RECENT:])}: the vocabulary lacks speeds"
    return rng.choices(pool, weights=[_COUNTER_WEIGHT if k == COUNTER else 1 for k in pool])[0]


def kind_bars(kind: str) -> tuple[int, ...]:
    """The bars an idea of *kind* may run (module docstring)."""
    return (_COUNTER_BARS if kind == COUNTER else _HEAVY_BARS if kind == HEAVY else _SLOW_BARS if kind in SEDATE
            else _SPRINT_BARS)
