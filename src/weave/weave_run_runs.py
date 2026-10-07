# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One episode bar's admissible RUNS, in rank order (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.2, S8.13.9 R1, R7).

Every candidate -- window x ordered line pair x prime/inverted x level 0..6 x each run part's two nearest seats, the
first run part's line above the second's -- is ranked (``weave_run_rank``) and then ADMITTED in that order by the
stated laws only: harmony on every beat, room for the walk, and CLEAN (no fault of the verified list added to the
woven bar before it and the episode so far). Each run is laid at the bar's two half-bar lines (two laps), at its level
plus each half bar's copy offset.
"""
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from itertools import permutations, product

from weave.weave_note import Placed
from weave.weave_run_admit import harmony_ok, room_ok
from weave.weave_run_place import heard, seated
from weave.weave_run_rank import RunMemory, literal, run_rank
from weave.weave_run_window import WINDOWS, RunSpec, bar_halves, window_lines
from weave.weave_walk_frame import DIATONIC, Frame


@dataclass(frozen=True)
class Run:
    spec: RunSpec
    bar: int                    # the episode bar
    placed: tuple[Placed, ...]
    key: tuple                  # its rank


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
    """Episode bar *u*'s admissible runs over the run notes so far (*uppers*), in rank order (module docstring)."""
    ks: list[int] = bar_halves(fr, u)
    lo, hi = fr.halves[ks[0]], fr.halves[ks[-1]] + fr.half
    for key, spec, placed in _ranked(fr, u, prev, memory, last_pitch):
        notes = heard(fr, uppers + placed)
        if not harmony_ok(fr, notes, max(lo, fr.start), hi) or not room_ok(fr, [n for n in notes if lo <= n.onset]):
            continue
        if fr.reader.added([n for n in notes if n.onset >= lo], list(fr.before) + [n for n in notes if n.onset < lo]):
            continue
        yield Run(spec=spec, bar=u, placed=tuple(placed), key=key)
