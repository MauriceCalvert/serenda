# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One episode bar's RUNS, SCORED and in the search's order (docs/Tier3_Design/fortspinnung/design_fortspinnung.md
S8.13.2, S8.13.9 R1, R7, S8.13.18).

Every candidate -- window x ordered line pair x prime/inverted x level 0..6 x each run part's two nearest seats, the
first run part's line above the second's -- is ranked (``weave_run_rank``). A run adding a HARD fault (the checker's
verdict, ``weave_walk_faults``) is refused; every other is SCORED (cost: each beat off the harmony, R7, and each
checker warning it adds to the woven bar before it and the episode so far; preference: each note under ROOM) and
ordered lexicographically by (harmony breaches, room breaches, rank) -- the checker read lazily, as each is drawn.
Each run is laid at the bar's two half-bar lines (two laps), at its level plus each half bar's copy offset.
"""
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations, product

from common.domain import Note
from weave.weave_note import Placed
from weave.weave_run_admit import harmony_breaches, room_breaches
from weave.weave_run_place import heard, seated
from weave.weave_run_rank import RunMemory, literal, run_rank
from weave.weave_run_window import WINDOWS, RunSpec, bar_halves, window_lines
from weave.weave_walk_faults import any_hard, cost_of
from weave.weave_walk_frame import DIATONIC, Frame


@dataclass(frozen=True)
class Run:
    spec: RunSpec
    bar: int                    # the episode bar
    placed: tuple[Placed, ...]
    key: tuple                  # its rank
    score: tuple[int, int] = (0, 0)     # (cost, preference breaches), S8.13.18


def _ranked(fr: Frame, u: int, prev: RunSpec | None, memory: RunMemory, last_pitch: Mapping[int, int]) -> list:
    ks: list[int] = bar_halves(fr, u)
    out: list = []
    for w, lines, inv in product(WINDOWS, permutations(range(len(fr.cx.lines)), 2), (False, True)):
        for level in range(DIATONIC):
            spec = RunSpec(w, lines, inv, level)
            if literal(fr, spec) in memory.literal:
                continue
            wl = window_lines(fr, spec, fr.half)
            onsets = [(fr.halves[k], level + fr.offsets[k] - fr.offsets[ks[0]]) for k in ks]
            options = [seated(fr, wl[i], part, onsets, last_pitch.get(part, fr.cx.centres[part]), f"run{u}")
                       for i, part in enumerate(fr.run_parts)]
            for upper, lower in product(*options):
                if sum(p.pitch for p in upper) / len(upper) <= sum(p.pitch for p in lower) / len(lower):
                    continue
                placed: list[Placed] = upper + lower
                out.append((run_rank(fr, spec, prev, memory, placed, ks, last_pitch), spec, placed))
    out.sort(key=lambda r: r[0])
    return out


def runs_for(fr: Frame, u: int, uppers: list[Placed], prev: RunSpec | None, memory: RunMemory,
             last_pitch: Mapping[int, int]) -> Iterator[Run]:
    """Episode bar *u*'s runs over the run notes so far (*uppers*) that add no HARD fault, each SCORED and in the
    search's order (module docstring): the runs breaking no harmony and no room at once in rank order, the others
    deferred and yielded after by (harmony breaches, room breaches, rank)."""
    ks: list[int] = bar_halves(fr, u)
    lo, hi = fr.halves[ks[0]], fr.halves[ks[-1]] + fr.half
    deferred: list[tuple[tuple, RunSpec, list[Placed], list[Note]]] = []
    for key, spec, placed in _ranked(fr, u, prev, memory, last_pitch):
        notes: list[Note] = heard(fr, uppers + placed)
        harm: int = harmony_breaches(fr, notes, max(lo, fr.start), hi)
        room: int = room_breaches(fr, [n for n in notes if lo <= n.onset])
        if harm or room:
            deferred.append(((harm, room, key), spec, placed, notes))
            continue
        yield from _scored(fr, u, lo, key, spec, placed, notes, (0, 0))
    for (harm, room, key), spec, placed, notes in sorted(deferred, key=lambda d: d[0]):
        yield from _scored(fr, u, lo, key, spec, placed, notes, (harm, room))


def _scored(fr: Frame, u: int, lo: Fraction, key: tuple, spec: RunSpec, placed: list[Placed], notes: list[Note],
            breaches: tuple[int, int]) -> Iterator[Run]:
    """The run, scored with the checker's costs, unless it adds a HARD fault."""
    faults = fr.reader.added([n for n in notes if n.onset >= lo], list(fr.before) + [n for n in notes if n.onset < lo])
    if not any_hard(faults):
        yield Run(spec=spec, bar=u, placed=tuple(placed), key=key, score=(breaches[0] + cost_of(faults), breaches[1]))
