# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A run's RANK and the piece's run MEMORY (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.2, S8.13.9 R1).

Lexicographic: inside an episode, KIN to the previous bar's run -- it CONTINUES the pair (the next window in the lines'
own order), else is its EXCHANGE (the other line above), else its INVERSION, else unrelated; an episode's first run is
NEW (no cell played in this piece) before a RETURN, and a return plays the LEAST-USED cells (summed plays, then least
recent). Then the material (a window from beat 3 or 2 before beat 1, prime before inverted), the complement with the
bass (sustain, then the pair's oblique share, highest first), the planned register band (fit inside first), the
smallest join, and the spec itself. A LITERAL repeat (the same cells, lines, key and level) is refused outright.
"""
from collections.abc import Mapping
from dataclasses import dataclass, field, replace

from weave.weave_note import Placed, to_notes
from weave.weave_run_admit import complement
from weave.weave_run_window import CONTINUE, MATERIAL, RunSpec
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


def run_rank(fr: Frame, spec: RunSpec, prev: RunSpec | None, memory: RunMemory, placed: list[Placed], ks: list[int],
             last_pitch: Mapping[int, int]) -> tuple:
    """The run's rank (module docstring); *ks* its bar's half bars, *last_pitch* each part's pitch before it."""
    lo, hi = fr.halves[ks[0]], fr.halves[ks[-1]] + fr.half
    sustain, oblique = complement(fr, to_notes(placed, fr.cx.key), lo, hi)
    reg = fr.ep.register
    band: int = sum(1 for p in placed if not reg[p.voice][0] <= p.pitch <= reg[p.voice][1]
                    ) if all(v in reg for v in fr.run_parts) else 0
    join: int = sum(abs(min((p for p in placed if p.voice == v), key=lambda p: p.onset).pitch
                        - last_pitch.get(v, fr.cx.centres[v])) for v in fr.run_parts)
    head: tuple = (kin_class(prev, spec),) if prev is not None else memory_rank(fr, spec, memory)
    return (*head, MATERIAL[spec.window], spec.inv, -round(sustain, 2), -round(oblique, 2), band, join,
            spec.window, spec.lines, spec.level)
