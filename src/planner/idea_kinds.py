"""The KINDS of an Adagio body's idea (docs/Tier3_Design/toccata.md S6k.5; the operator, 2026-10-07: *"rhythm should
speed up and slow down at each idea (a slow for a few bars, faster for a few, a few sudden unexpected heavy chords, a
light sprint, and so on)"*, *"the most important thing is variety"*, *"some sections should be ferociously difficult to
play"*).

Each kind fills its half bars with cells at its own SPEED (`CellRow.speed`, the figured line's commonest gap):
- SLOW: Bach's cells at the eighth;
- FIGURE: his cells at the sixteenth;
- RUN: his cells at the 32nd (910/1, 911/1), one line running;
- RACE: a RUN cell with the other outer line running too, its steps negated -- both hands at the 32nd in contrary
  motion, the ferocious kind (his ask; the hand-reach check is the floor);
- RECIT: 903/1's Recitativ half bars (S6l): a declamatory line over its held chord, a fresh cell every half bar; its
  speed FREE (`None`), unlike every measured speed;
- HEAVY: `HEAVY_CELL`, chords struck on each beat and DETACHED -- the upper parts sound an eighth and fall silent while
  the bass sustains, one bar at most (`planner.idea_plan`): his *"lighter, less plodding"* (S6k.6) on the block of
  quarter chords he heard plod in D/1004 `_t2k`.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from planner.cell_rows import CellRow, Line

SLOW: str = "slow"
FIGURE: str = "figure"
RUN: str = "run"
RACE: str = "race"
HEAVY: str = "heavy"
RECIT: str = "recit"
KINDS: tuple[str, ...] = (SLOW, FIGURE, RUN, RACE, HEAVY, RECIT)
_QUARTER: Fraction = Fraction(1, 4)
SPEEDS: dict[str, Fraction | None] = {SLOW: Fraction(1, 8), FIGURE: Fraction(1, 16), RUN: Fraction(1, 32),
                                      RACE: Fraction(1, 32), HEAVY: _QUARTER, RECIT: None}
_EIGHTH: Fraction = Fraction(1, 8)
_STRUCK: Line = Line((Fraction(0), _QUARTER), (0, 0))
HEAVY_CELL: CellRow = CellRow(top=_STRUCK, bass=Line((Fraction(0),), (0,)), inner=_STRUCK, count=1,
                              works=("S6k heavy",), detached=_EIGHTH)


def raced(cell: CellRow) -> CellRow:
    """RACE: *cell*'s running line in BOTH outer parts, the other's steps negated (contrary motion)."""
    if cell.figured == "bass":
        return replace(cell, top=Line(cell.bass.onsets, tuple(-s for s in cell.bass.steps)))
    return replace(cell, bass=Line(cell.top.onsets, tuple(-s for s in cell.top.steps)))


def kind_cells(cells: tuple[CellRow, ...], kind: str, *, recit: tuple[CellRow, ...] = ()) -> tuple[CellRow, ...]:
    """The cells for *kind* (module docstring): Bach's Adagio *cells* at its speed, or the Recitativ's *recit*; empty
    where there are none."""
    if kind == HEAVY:
        return (HEAVY_CELL,)
    if kind == RECIT:
        return recit
    pool = tuple(c for c in cells if c.speed == SPEEDS[RUN if kind == RACE else kind])
    return tuple(raced(c) for c in pool) if kind == RACE else pool
