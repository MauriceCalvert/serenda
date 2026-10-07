"""The Adagio body's IDEAS (docs/Tier3_Design/toccata.md S6k.5; the operator, 2026-10-07: *"toccatas are for showing
off ... rhythm should speed up and slow down at each idea"*, *"the most important thing is variety"*, *"in a toccata,
anything goes, let rip"*; earlier the same day, *"use memory to borrow snippets from previous ideas"*).

- **The chain.** The body is a chain of ideas of `_LENGTHS` bars each (a HEAVY one `_HEAVY_BARS`: S6k.6), drawn on its
  own salt and cut at every key area's first bar: an idea never crosses an area's seam (Bach's stretch of one texture
  and speed lasts 1-2 bars, S6k.1).
- **The kind** (`planner.idea_kinds`): none of the last `_RECENT` kinds, and at another SPEED than the idea before
  (Bach changes speed between stretches in 0.80-0.93, S6k.1 rule 1); the kinds weigh equal (*"anything goes"*); a kind
  with no cell at its speed is never drawn.
- **Memory.** A kind's RETURN replays its first idea's cell and variant (his *"borrow snippets"*).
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
from dataclasses import dataclass

from planner.cell_rows import CellRow
from planner.idea_kinds import HEAVY, KINDS, RECIT, SPEEDS, kind_cells
from planner.rhythm_devices import BROADENED, DEVICES, PLAIN, apply

_IDEA_SALT: int = 0x1DEA        # the ideas' stream (separate from every other plan draw)
_LENGTHS: tuple[int, ...] = (1, 2, 3)   # an idea's bars: his "a few bars", Bach's 1-2 (S6k.1 rule 2)
_HEAVY_BARS: int = 1            # struck chords interject, never settle: his "lighter, less plodding" (S6k.6)
_RECENT: int = 2                # an idea's kind is none of this many before it


@dataclass(frozen=True)
class Idea:
    start_bar: int
    bars: int
    kind: str                       # `planner.idea_kinds.KINDS`
    device: str                     # `planner.rhythm_devices.DEVICES`
    cell: CellRow
    variant: CellRow                # the cycle's second cell: the kind's speed, other figured onsets where any
    sequence: tuple[CellRow, ...] = ()  # RECIT: a fresh cell each half bar (S6l); empty for every other kind


@dataclass(frozen=True)
class Role:
    """What one half bar plays: its cell as sounded, and how it came to be (for the trace)."""
    cell: CellRow
    kind: str                   # cell | answer | variant | fragment | broadened | recit | held


def _kind(*, cells: tuple[CellRow, ...], recit: tuple[CellRow, ...], ideas: list[Idea], rng: random.Random) -> str:
    recent = {i.kind for i in ideas[-_RECENT:]}
    pool = [k for k in KINDS if k not in recent and kind_cells(cells, k, recit=recit)
            and (not ideas or SPEEDS[k] != SPEEDS[ideas[-1].kind])]
    assert pool, f"no idea kind is drawable after {[i.kind for i in ideas[-_RECENT:]]}: the vocabulary lacks speeds"
    return rng.choice(pool)


def _cells(*, pool: tuple[CellRow, ...], kind: str, ideas: list[Idea],
           rng: random.Random) -> tuple[CellRow, CellRow]:
    """The idea's cell and variant: its kind's first idea's where it returns (memory), else drawn by Bach's counts."""
    first = next((i for i in ideas if i.kind == kind), None)
    if first is not None:
        return first.cell, first.variant
    cell = rng.choices(pool, weights=[c.count for c in pool])[0]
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
               seed: int, recit: tuple[CellRow, ...] = ()) -> tuple[Idea, ...]:
    """The body's ideas over bars *start*.. (module docstring); *recit* is the RECIT kind's vocabulary (none: no RECIT)."""
    assert cells and bars >= 1, f"the body's {bars} bars need one or more, and the vocabulary cells"
    rng = random.Random(seed + _IDEA_SALT)
    ideas: list[Idea] = []
    at: int = start
    for seam in sorted({a for a in area_starts if start < a < start + bars} | {start + bars}):
        while at < seam:
            kind: str = _kind(cells=cells, recit=recit, ideas=ideas, rng=rng)
            n: int = min(seam - at, _HEAVY_BARS if kind == HEAVY else rng.choice(_LENGTHS))
            pool = kind_cells(cells, kind, recit=recit)
            cell, variant = _cells(pool=pool, kind=kind, ideas=ideas, rng=rng)
            ideas.append(Idea(start_bar=at, bars=n, kind=kind, device=_device(cell=cell, ideas=ideas, rng=rng),
                              cell=cell, variant=variant,
                              sequence=_sequence(pool=pool, kind=kind, halves=2 * n, ideas=ideas, rng=rng)))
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
    return tuple(_role(idea, j=j) for idea in ideas for j in range(2 * idea.bars))
