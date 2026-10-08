# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The piece's run MEMORY and the run rank's pieces (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.2,
S8.13.9 R1, S8.14.12).

The memory: the cells played (count and the last episode each was played in), the LITERAL runs (refused outright: the
same cells, lines, key and level), the walk's bars heard. ``memory_rank``: NEW (no cell played in this piece) before a
RETURN, the least-used cells, the least recent. ``kin_class``: the next run CONTINUES the pair (the next window in the
lines' own order), else is its EXCHANGE (the other line above), else its INVERSION, else unrelated.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field, replace

from weave.weave_run_window import CONTINUE, RunSpec
from weave.weave_walk_frame import Frame

Cell = tuple[int, int, bool]


@dataclass(frozen=True)
class RunMemory:
    """The cells played in this piece (count and the last episode each was played in), the literal runs, and the
    walk's bars already heard."""
    plays: Mapping[Cell, int] = field(default_factory=dict)
    last: Mapping[Cell, int] = field(default_factory=dict)
    literal: frozenset[tuple] = frozenset()
    walked: frozenset[int] = frozenset()   # the walk's full bars already heard (``weave_ep_trans.bar_code``, S8.14.12)
    # Each walked episode's run per bar (None on its landing), by plan index: what a planned RETURN restates
    # (``EpisodeSpec.returns``; toccata_implement.md S4c item 5).
    episodes: Mapping[int, tuple[RunSpec | None, ...]] = field(default_factory=dict)


def literal(fr: Frame, spec: RunSpec) -> tuple:
    return spec.cells(fr.beat), spec.lines, fr.cx.key, spec.level


def remember(memory: RunMemory, fr: Frame, spec: RunSpec) -> RunMemory:
    """*memory* with the run *spec* of episode ``fr.index`` played."""
    cells = spec.cells(fr.beat)
    return replace(memory, plays={**memory.plays, **{c: memory.plays.get(c, 0) + 1 for c in cells}},
                   last={**memory.last, **{c: fr.index for c in cells}}, literal=memory.literal | {literal(fr, spec)})


def kin_class(prev: RunSpec, spec: RunSpec) -> int:
    if spec.lines == prev.lines and spec.inv == prev.inv and CONTINUE.get(prev.window) == spec.window:
        return 0
    if spec.window == prev.window and spec.lines == prev.lines[::-1] and spec.inv == prev.inv:
        return 1
    if spec.window == prev.window and set(spec.lines) == set(prev.lines) and spec.inv != prev.inv:
        return 2
    return 3


def memory_rank(fr: Frame, spec: RunSpec, memory: RunMemory) -> tuple:
    cells = spec.cells(fr.beat)
    return (any(c in memory.plays for c in cells), sum(memory.plays.get(c, 0) for c in cells),
            max((memory.last.get(c, -1) for c in cells), default=-1))
