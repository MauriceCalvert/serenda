"""The Adagio body's IDEAS (docs/Tier3_Design/toccata.md S6k.5; the operator, 2026-10-07: *"toccatas are for showing
off ... rhythm should speed up and slow down at each idea"*, *"the most important thing is variety"*, *"in a capriccio,
anything goes, let rip"*; earlier the same day, *"use memory to borrow snippets from previous ideas"*).

- **The chain.** The body is a chain of ideas, each its kind's bars (`planner.idea_kinds.kind_bars`), drawn on its
  own salt and cut at every key area's first bar: an idea never crosses an area's seam (Bach's stretch of one texture
  and speed lasts 1-2 bars, S6k.1).
- **The kind** (`planner.idea_kinds.draw_kind`, S6n): at another SPEED than the idea before, mostly COUNTER (the fast
  sections' counterpoint: his *"the majority must be intense, intricate counterpoint"*), a sedate kind once at most.
- **Memory.** A kind's RETURN replays its first idea's cell and variant (his *"borrow snippets"*); a COUNTER return
  keeps the cell, the subject, and draws a fresh variant (S6n.4).
- **The device** (`planner.rhythm_devices`): one per idea, never the previous idea's, drawn among those that apply to
  its cell. BROADENED broadens the idea's last half bar (a written-out ritardando); any other device re-times every
  half bar of the idea where it applies.
- **RECIT** (S6l) is the exception: a fresh Recitativ cell every half bar (`_sequence`), no cycle and no fragment; a
  return replays its first idea's half bars.
- **Development** (`_role`): a three-bar CYCLE -- the cell and its answer; the variant and its answer; the inverted
  answer and the cell -- each half bar under the idea's device; the idea's last half bar FRAGMENTED (BROADENED where
  that is the device).

A pure function of the draw (A005): the plan reads it once.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, replace

from planner.cell_rows import CellRow
from planner.idea_kinds import COUNTER, RECIT, draw_kind, kind_bars, kind_cells
from planner.rhythm_devices import BROADENED, DEVICES, PLAIN, apply

_IDEA_SALT: int = 0x1DEA        # the ideas' stream (separate from every other plan draw)


@dataclass(frozen=True)
class Idea:
    start_bar: int
    bars: int
    kind: str                       # `planner.idea_kinds.KINDS`
    device: str                     # `planner.rhythm_devices.DEVICES`
    cell: CellRow
    variant: CellRow                # the cycle's second cell: the kind's speed, other figured onsets where any
    sequence: tuple[CellRow, ...] = ()  # RECIT: a fresh cell each half bar (S6l); empty for every other kind
    pool: tuple[CellRow, ...] = ()      # its kind's cells by Bach's counts: a half bar's alternates (S6n.5)


# A half bar whose idea an INNER part carries (the arioso's sigh in the walker, toccata.md S6bb): its walker must walk,
# as the top must play its line (`planner.chordal_suspend.head_sets`).
INNER_CARRIES: str = "inner"


@dataclass(frozen=True)
class Role:
    """What one half bar plays: its cell as sounded, and how it came to be (for the trace)."""
    cell: CellRow
    kind: str                   # cell | answer | variant | fragment | broadened | recit | yielded | held | INNER_CARRIES
    alternates: tuple[CellRow, ...] = ()    # the cells it yields to, in order, where its own cannot be played (S6n.5)


def _cells(*, pool: tuple[CellRow, ...], kind: str, ideas: list[Idea],
           rng: random.Random) -> tuple[CellRow, CellRow]:
    """The idea's cell and variant: its kind's first idea's where it returns (memory), else drawn by Bach's counts. A
    COUNTER return keeps the cell (the subject) and draws a fresh variant: the body's majority kind would otherwise be
    two cells all through (S6n.4)."""
    first = next((i for i in ideas if i.kind == kind), None)
    if first is not None and kind != COUNTER:
        return first.cell, first.variant
    cell = first.cell if first is not None else rng.choices(pool, weights=[c.count for c in pool])[0]
    others = [c for c in pool if c.figure_onsets != cell.figure_onsets] or [c for c in pool if c != cell] or [cell]
    return cell, rng.choices(others, weights=[c.count for c in others])[0]


def _sequence(*, pool: tuple[CellRow, ...], kind: str, halves: int, ideas: list[Idea],
              rng: random.Random) -> tuple[CellRow, ...]:
    """RECIT's half bars (S6l): its first idea's, replayed (memory), else drawn by Bach's counts, never the same cell
    twice running (the Recitativ renews its rhythm in 40 of 51 half bars)."""
    if kind != RECIT:
        return ()
    first = next((i for i in ideas if i.kind == kind), None)
    if first is not None:
        return tuple(first.sequence[j % len(first.sequence)] for j in range(halves))  # lawcheck: L028 a replay
    out: list[CellRow] = []
    for _j in range(halves):
        fresh = [c for c in pool if not out or c != out[-1]] or list(pool)
        out.append(rng.choices(fresh, weights=[c.count for c in fresh])[0])
    return tuple(out)


def _device(*, cell: CellRow, ideas: list[Idea], rng: random.Random) -> str:
    prev = ideas[-1].device if ideas else None
    pool = [d for d in DEVICES if d != prev and apply(d, cell) is not None]
    return rng.choice(pool or [PLAIN])


def plan_ideas(*, cells: tuple[CellRow, ...], start: int, bars: int, area_starts: tuple[int, ...],
               seed: int, recit: tuple[CellRow, ...] = (), fast: tuple[CellRow, ...] = ()) -> tuple[Idea, ...]:
    """The body's ideas over bars *start*.. (module docstring); *recit* is the RECIT kind's vocabulary (none: no RECIT),
    *fast* the COUNTER kind's (none: no COUNTER)."""
    assert cells and bars >= 1, f"the body's {bars} bars need one or more, and the vocabulary cells"
    rng = random.Random(seed + _IDEA_SALT)
    ideas: list[Idea] = []
    at: int = start
    for seam in sorted({a for a in area_starts if start < a < start + bars} | {start + bars}):
        while at < seam:
            kind: str = draw_kind(cells=cells, recit=recit, fast=fast, before=tuple(i.kind for i in ideas), rng=rng)
            n: int = min(seam - at, rng.choice(kind_bars(kind)))
            pool = kind_cells(cells, kind, recit=recit, fast=fast)
            cell, variant = _cells(pool=pool, kind=kind, ideas=ideas, rng=rng)
            ideas.append(Idea(start_bar=at, bars=n, kind=kind, device=_device(cell=cell, ideas=ideas, rng=rng),
                              cell=cell, variant=variant,
                              sequence=_sequence(pool=pool, kind=kind, halves=2 * n, ideas=ideas, rng=rng),
                              pool=tuple(sorted(pool, key=lambda c: -c.count))))
            at += n
    return tuple(ideas)


def _cycle(idea: Idea, *, bar: int, half: int) -> Role:
    """The development's three-bar CYCLE (module docstring); RECIT's own fresh half bar instead."""
    if idea.sequence:
        return Role(idea.sequence[2 * bar + half], "recit")
    cell = idea.cell
    order: tuple[tuple[Role, Role], ...] = (
        (Role(cell, "cell"), Role(cell.answered(inverted=False), "answer")),
        (Role(idea.variant, "variant"), Role(idea.variant.answered(inverted=False), "answer")),
        (Role(cell.answered(inverted=True), "answer"), Role(cell, "cell")))
    return order[bar % len(order)][half]  # lawcheck: L028 the cycle's bar


def _role(idea: Idea, *, j: int) -> Role:
    bar: int = j // 2  # lawcheck: L028 a half-bar index halved is its bar's index
    half: int = j % 2  # lawcheck: L028 a half bar's place in its bar
    base: Role = _cycle(idea, bar=bar, half=half)
    if j < 2 * idea.bars - 1:
        done = None if idea.device == BROADENED else apply(idea.device, base.cell)
        return Role(done or base.cell, base.kind)
    broad = apply(BROADENED, base.cell) if idea.device == BROADENED else None
    if broad is not None:
        return Role(broad, "broadened")
    done = apply(idea.device, base.cell) or base.cell
    return Role(done, base.kind) if idea.sequence else Role(done.fragment(), "fragment")


def roles(ideas: tuple[Idea, ...]) -> tuple[Role, ...]:
    """One role a half bar, in order over the ideas (module docstring)."""
    return tuple(replace(_role(idea, j=j), alternates=idea.pool) for idea in ideas for j in range(2 * idea.bars))
