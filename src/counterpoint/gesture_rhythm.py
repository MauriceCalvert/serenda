# Duration convention: whole-note units; the composer works in GRID CELLS (window.unit each).

"""WHERE the subject composer's rhythm comes from (canon_breathing_solution.md Stage A1/A2, spec
S1.2/S2.3).

`gesture_compose` used to hold three constants -- a fixed `(1/4, 1/4)` duration window, a 4-cell
breath and a 4-cell close -- so a composed subject could not hold a note longer than a crotchet and
could not rest at all. Bach's canonic voices hold at least a minim in every one of the thirteen
canons and rest 4-20% of the time (design section 2.1). Those three constants are therefore a
DRAW from a mined table (A003/D018), and which table is a genre key.

Two sources, one interface. `inventions` returns exactly the old constants for every rng, so every
caller that does not ask for the canon table is byte-identical. `canon` reads the canon rhythm mine
for the frame's metre class and draws: the window's longest value from the class's 2-bar-window
minim share, the breath and the close arrival from its long-value share, and the breath's REST from
its rest-length share. A class the mine marked `insufficient_n`, or a missing file, REFUSES naming
the mine (L021) -- there is no fallback to the invention constants, because a canon composed on the
invention grammar is the thing this exists to stop.
"""

import random
from dataclasses import dataclass
from fractions import Fraction

from common.constants import (
    CANON_LONG_VALUES,
    SUBJECT_RHYTHM_INVENTIONS,
    SUBJECT_RHYTHM_SOURCES,
)
from counterpoint.duration_window import DurationWindow, default_window
from theory.metre import metre_class
from counterpoint.gesture_rhythm_table import CanonRhythmTable, canon_rhythm_table

# The grid the composer assembles on stays a 1/16 whatever the window's longest value: the
# duration window is (longest, ratiospan) and the cell is their product, so a minim window takes
# ratiospan 1/8 and a crotchet window 1/4 -- both landing on the same 1/16 cell (design S3).
_GRID_UNIT: Fraction = Fraction(1, 16)
# The two longest values a composed subject may carry. A crotchet is the invention ceiling; a minim
# is what the corpus adds (every canonic voice holds one somewhere). A dotted minim in a two-bar
# 4/4 frame would leave the Fortspinnung no room, so the alphabet stops at the half note.
_LONGEST_VALUES: tuple[Fraction, Fraction] = (Fraction(1, 4), Fraction(1, 2))
_MINIM: Fraction = Fraction(1, 2)


@dataclass(frozen=True)
class RhythmDraw:
    """One subject's drawn rhythm envelope. `breath_cells` is the seam hold and
    `close_final_cells` the Kadenz arrival, both in window cells; `rest_cells` is how many of the
    breath's cells are SILENCE (0 = legato, the invention behaviour)."""

    window: DurationWindow
    breath_cells: int
    close_final_cells: int
    rest_cells: int

    def __post_init__(self) -> None:
        assert self.breath_cells >= 1 and self.close_final_cells >= 1, (
            f"a breath and a close arrival are at least one cell; got breath "
            f"{self.breath_cells}, close {self.close_final_cells}")
        assert 0 <= self.rest_cells < self.breath_cells, (
            f"a breath of {self.breath_cells} cells cannot rest for {self.rest_cells} of them; "
            f"the note must still sound for at least one cell")


class RhythmSource:
    """The subject composer's rhythm draw, by source name and the frame's metre."""

    def __init__(self, *, name: str, metre: tuple[int, int]) -> None:
        assert name in SUBJECT_RHYTHM_SOURCES, (
            f"unknown subject_rhythm_source {name!r}; the sources are "
            f"{list(SUBJECT_RHYTHM_SOURCES)} -- fix the genre YAML")
        self._name: str = name
        self._metre: tuple[int, int] = metre

    def draw(self, *, rng: random.Random) -> RhythmDraw:
        """One subject's rhythm envelope. Deterministic in `rng` (A005)."""
        if self._name == SUBJECT_RHYTHM_INVENTIONS:
            return RhythmDraw(window=default_window(), breath_cells=4,  # lawcheck: L029 the invention grammar's own constants, kept verbatim so every non-canon caller is byte-identical; the canon source below draws
                              close_final_cells=4, rest_cells=0)
        return self._draw_canon(rng=rng)

    def _draw_canon(self, *, rng: random.Random) -> RhythmDraw:
        """The canon draw: the window's longest value by the class's 2-bar minim share, the breath
        and the close arrival from its long-value share, the breath's rest from its rest lengths."""
        table = canon_rhythm_table(cls=metre_class(metre=self._metre))
        longest: Fraction = (
            _MINIM if rng.random() < table.window_minim_share else _LONGEST_VALUES[0])
        window = DurationWindow(longest=longest, ratiospan=_GRID_UNIT / longest)
        breath: int = _draw_long_cells(rng=rng, table=table, longest=longest)
        rest: int = _draw_rest_cells(rng=rng, table=table, breath_cells=breath)
        return RhythmDraw(window=window, breath_cells=breath,
                          close_final_cells=_draw_long_cells(rng=rng, table=table, longest=longest),
                          rest_cells=rest)


def _draw_long_cells(
    *, rng: random.Random, table: CanonRhythmTable, longest: Fraction,
) -> int:
    """A held value drawn from the class's long-value share, restricted to values the window
    admits, in 1/16 cells."""
    legal: list[Fraction] = [v for v in CANON_LONG_VALUES
                             if v <= longest and v in table.long_value_share]
    assert legal, (
        f"the canon rhythm table records no long value at or under {longest} (it holds "
        f"{sorted(table.long_value_share)}); re-mine with tools/research/mine_canon_rhythm.py")
    value: Fraction = rng.choices(legal, weights=[table.long_value_share[v] for v in legal])[0]
    return int(value / _GRID_UNIT)


def _draw_rest_cells(
    *, rng: random.Random, table: CanonRhythmTable, breath_cells: int,
) -> int:
    """How many of the breath's cells are silence: a rest is drawn at the class's 2-bar rest share,
    its length from the class's rest lengths, clipped so the note still sounds for one cell."""
    if rng.random() >= table.window_rest_share:
        return 0
    lengths: list[Fraction] = sorted(table.rest_length_share)
    value: Fraction = rng.choices(lengths, weights=[table.rest_length_share[v] for v in lengths])[0]
    return min(breath_cells - 1, max(0, int(value / _GRID_UNIT)))
