# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""A RUN's material: a half-bar WINDOW of two lines of the certified complex (docs/Tier3_Design/fortspinnung/design_fortspinnung.md
S8.13.2, S8.13.9 R1).

A run plays one window of two of the complex's lines (S+CS1, S+CS2 or CS1+CS2, each pair certified invertible at the
octave), the first named line in the first run part, prime or both INVERTED (mirrored diatonically -- Bach inverts a
third to a half of his matched notes; the gate decides), at a LEVEL 0..6, twice in its bar (two laps at the plan's
copy offsets). Its CELLS -- (line, beat, prime or inverted) -- are what the episode's memory keys (critiques M6, B8).
"""
from dataclasses import dataclass
from fractions import Fraction

from weave.weave_line import WeaveLine, inverted
from weave.weave_walk_frame import Frame

# A window opens on beat 1, 2 or 3 (as a bar offset); the tail and the countersubject first (S1 fact 4).
WINDOWS: tuple[Fraction, ...] = (Fraction(0), Fraction(1, 4), Fraction(1, 2))
MATERIAL: dict[Fraction, int] = {Fraction(1, 2): 0, Fraction(1, 4): 1, Fraction(0): 2}
# R1 KIN: the next window in the lines' own order (a half bar on, wrapping).
CONTINUE: dict[Fraction, Fraction] = {Fraction(0): Fraction(1, 2), Fraction(1, 2): Fraction(0)}
_CELL_BEATS: int = 2            # a half-bar window holds two beat cells


@dataclass(frozen=True)
class RunSpec:
    window: Fraction
    lines: tuple[int, int]      # (the line in run_parts[0], the line in run_parts[1])
    inv: bool
    level: int

    def cells(self, beat: Fraction) -> frozenset[tuple[int, int, bool]]:
        first: int = int(self.window / beat)
        return frozenset((ln, first + i, self.inv) for ln in self.lines for i in range(_CELL_BEATS))


def cut(line: WeaveLine, lo: Fraction, length: Fraction) -> WeaveLine:
    """[lo, lo + length) of *line*, a note sounding into it starting at its edge."""
    hi: Fraction = lo + length
    degs: list[int] = []
    durs: list[Fraction] = []
    pls: list[int] = []
    on: Fraction = Fraction(0)
    for deg, dur, pl in zip(line.degrees, line.durations, line.pitch_levels):
        off: Fraction = on + dur
        if off > lo and on < hi:
            degs.append(deg)
            durs.append(min(off, hi) - max(on, lo))
            pls.append(pl)
        on = off
    assert degs, f"{line.name}: no note sounds in [{lo}, {hi})"
    return WeaveLine(tuple(degs), tuple(durs), tuple(p - pls[0] for p in pls), f"{line.name}[{lo}+{length}]")


def window_lines(fr: Frame, spec: RunSpec, length: Fraction) -> list[WeaveLine]:
    """The run's two lines cut to its window (*length* long from it), inverted where the run is."""
    out: list[WeaveLine] = [cut(fr.cx.lines[i], spec.window, length) for i in spec.lines]
    return [inverted(ln, 0) for ln in out] if spec.inv else out


def bar_halves(fr: Frame, u: int) -> list[int]:
    """The indices into ``fr.halves`` of episode bar *u*."""
    return [k for k, t in enumerate(fr.halves) if fr.bar_index(t) == u]
