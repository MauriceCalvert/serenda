"""The Adagio body's IDEAS (docs/Tier3_Design/toccata.md S6i.2-S6i.3; the operator, 2026-10-07: *"make an idea, develop
it for maybe 10 bars. then a completely new idea. use memory to borrow snippets from previous ideas"*).

- **Ideas.** The body is cut into `max(2, round(bars / IDEA_BARS))` ideas of near-equal length, each boundary snapped to a
  key area's first bar within `_SNAP` bars of it. Each idea takes one CELL whole (`planner.cell_rows`), drawn on its own
  salt weighted by how often Bach writes it. A new idea is completely NEW: its rhythm (its two lines' onsets) is no
  earlier idea's, and its figured line (top or bass) is the other one from the idea before, wherever the vocabulary
  allows.
- **Development** (half bar by half bar, never a literal restatement): a four-bar CYCLE (`_cycle`) of the cell, its
  ANSWER (the top's line and the bass's swapped, 913 handing its figure to the bass), the answer INVERTED and the cell
  FRAGMENTED, each bar ordering them anew; on the idea's last bar, cell and answer both fragmented.
- **Memory.** In every idea after the first, an earlier idea's WHOLE cell takes the second half of the idea's third bar
  and of the bar two before its end: the latest idea first, then the first.

A pure function of the draw (A005): the plan reads it once.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from planner.cell_rows import CellRow

IDEA_BARS: int = 10             # his "maybe 10 bars"
_SNAP: int = 2                  # a boundary moves this far at most to meet a key area's first bar
_IDEA_SALT: int = 0x1DEA        # the ideas' stream (separate from every other plan draw)
_QUOTE_BAR: int = 2             # the idea's third bar (0-based) quotes the latest idea
_QUOTE_FROM_END: int = 3        # ... and the bar two before its last quotes the first


@dataclass(frozen=True)
class Idea:
    start_bar: int
    bars: int
    cell: CellRow


@dataclass(frozen=True)
class Role:
    """What one half bar plays: its cell as sounded, and how it came to be (for the trace)."""
    cell: CellRow
    kind: str                   # cell | answer | fragment | quote


def _bounds(*, start: int, bars: int, area_starts: tuple[int, ...]) -> list[int]:
    n: int = max(2, round(bars / IDEA_BARS))
    out: list[int] = [start]
    for i in range(1, n):
        ideal: int = start + round(i * bars / n)
        near = [a for a in area_starts if abs(a - ideal) <= _SNAP and out[-1] < a < start + bars]
        out.append(min(near, key=lambda a: (abs(a - ideal), a)) if near else ideal)
    return out + [start + bars]


def _draw(*, cells: tuple[CellRow, ...], ideas: list[Idea], rng: random.Random) -> CellRow:
    used = {i.cell.rhythm for i in ideas}
    fresh = [c for c in cells if c.rhythm not in used] or list(cells)
    other = [c for c in fresh if not ideas or c.figured != ideas[-1].cell.figured] or fresh
    return rng.choices(other, weights=[c.count for c in other])[0]


def plan_ideas(*, cells: tuple[CellRow, ...], start: int, bars: int, area_starts: tuple[int, ...],
               seed: int) -> tuple[Idea, ...]:
    """The body's ideas over bars *start*.. (module docstring)."""
    assert cells and bars >= 2, f"the body's {bars} bars need two or more, and the vocabulary cells"
    rng = random.Random(seed + _IDEA_SALT)
    bounds: list[int] = _bounds(start=start, bars=bars, area_starts=area_starts)
    ideas: list[Idea] = []
    for a, b in zip(bounds, bounds[1:]):
        ideas.append(Idea(start_bar=a, bars=b - a, cell=_draw(cells=cells, ideas=ideas, rng=rng)))
    return tuple(ideas)


def _cycle(cell: CellRow, *, bar: int, half: int) -> Role:
    """The development's four-bar CYCLE (S6i.3, after the first compose: a cell and its answer every bar renewed the
    top's rhythm in 0.46 of bars against Bach's 0.69-1.00): each bar orders the idea's material differently, so its
    rhythm is new while its material is the idea's -- the cell and its answer; the inverted answer and the cell; the
    cell and its fragment; the answer and its inversion."""
    answer, inverted = cell.answered(inverted=False), cell.answered(inverted=True)
    order: tuple[tuple[Role, Role], ...] = (
        (Role(cell, "cell"), Role(answer, "answer")), (Role(inverted, "answer"), Role(cell, "cell")),
        (Role(cell, "cell"), Role(cell.fragment(), "fragment")), (Role(answer, "answer"), Role(inverted, "answer")))
    return order[bar % len(order)][half]  # lawcheck: L028 the cycle's bar


def _role(ideas: tuple[Idea, ...], *, k: int, j: int) -> Role:
    idea: Idea = ideas[k]
    bar: int = j // 2  # lawcheck: L028 a half-bar index halved is its bar's index
    half: int = j % 2  # lawcheck: L028 a half bar's place in its bar
    if bar == idea.bars - 1:
        return Role(idea.cell.fragment() if half == 0 else idea.cell.answered(inverted=False).fragment(), "fragment")
    if half and k and bar in (_QUOTE_BAR, idea.bars - _QUOTE_FROM_END):
        return Role(ideas[k - 1].cell if bar == _QUOTE_BAR else ideas[0].cell, "quote")
    return _cycle(idea.cell, bar=bar, half=half)


def roles(ideas: tuple[Idea, ...]) -> tuple[Role, ...]:
    """One role a half bar, in order over the ideas (module docstring)."""
    return tuple(_role(ideas, k=k, j=j) for k, idea in enumerate(ideas) for j in range(2 * idea.bars))
