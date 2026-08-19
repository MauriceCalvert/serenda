"""Prelude-figure SUITABILITY -- a selection over the mined invariant cells (`extract_cell_vocab`).

The mine admits every movement's invariant cell, of any genre. A PRELUDE figure is the subset that
RUNS -- dense enough, and short-valued enough, to carry a perpetual-motion prelude when the device
schedule tiles it -- that PERVADES its source (not a mere opening flourish which clears the 8-bar
count but vanishes after), and that does not PAUSE on a held note. Drawing the figure from only the
~20 motion-prelude movements gave 4 cells, so two seeds routinely drew the SAME figure and sounded
identical; mining the whole DB and keeping this subset widens the pool (operator ruling 2026-08-19).

Kept SEPARATE from the mine (this module, not `extract_cell_vocab`) because it is a different
concept -- the mine PRODUCES a cell per movement, this JUDGES which of those cells is a prelude
figure -- and the seam keeps each module one idea (L002).

The floors are grounded in the four exemplar prelude cells (BWV 846/847/850/872), whose measured
profile is 8-16 notes/bar with a short-note (<=1/16) fraction of 0.75-1.0; density's floor is the
least-dense exemplar (872, at 8). The short-note floor is set one notch BELOW the exemplar minimum
(0.6 vs 0.75) on purpose -- a permissive net that coverage and the ear then cull. The coverage floor
(0.15) and the held-note rule are the operator's. These are documented SELECTION thresholds, not a
hidden tuning: the audition is the final gate.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.device.extract_cell_vocab import MinedCell

_PRELUDE_MIN_DENSITY: float = 8.0           # notes per bar; the least-dense exemplar (872) sits here
_PRELUDE_MIN_SHORT_FRACTION: float = 0.6    # share of notes at a sixteenth or shorter (running-ness)
_PRELUDE_MIN_COVERAGE: float = 0.15         # the figure must pervade >= this share of its source
# A prelude figure RUNS; it does not pause. A single note lasting half the bar or more is a rest in
# the motion, not part of the figure -- it lifted a chorale/adagio's melisma into the pool (BWV 362's
# half-note tail). Reject a cell holding such a note (operator ruling 2026-08-19). The floor is HALF
# the bar so 872's 5/16 notes (well under half a 4/4 bar) survive -- the ear already approved them.
_PRELUDE_HELD_NOTE_BAR_FRACTION: Fraction = Fraction(1, 2)
_SIXTEENTH: Fraction = Fraction(1, 16)


def cell_bar_length(cell: MinedCell) -> Fraction:
    """The source metre's bar length in whole-note units, from `MinedCell.metre` ('4/4' -> 1)."""
    num, den = (int(x) for x in cell.metre.split("/"))
    return Fraction(num, den)


def cell_density(cell: MinedCell) -> float:
    """Notes per bar of the cell's statement -- how fast the figure runs, metre-independent."""
    span: Fraction = sum(cell.durations, Fraction(0))
    assert span > 0, f"cell {cell.catalog_number}/{cell.ordinal} has a zero-span statement"
    return float(len(cell.durations) * cell_bar_length(cell) / span)


def cell_short_fraction(cell: MinedCell) -> float:
    """Share of the cell's notes whose value is a sixteenth or shorter -- its running-ness."""
    return sum(1 for d in cell.durations if d <= _SIXTEENTH) / len(cell.durations)


def cell_longest_note_fraction(cell: MinedCell) -> Fraction:
    """The longest note as a fraction of the bar -- how far the figure pauses on one note."""
    return max(cell.durations) / cell_bar_length(cell)


def is_prelude_suitable(cell: MinedCell) -> bool:
    """A running figure that pervades its source: the subset of mined cells fit to tile a
    perpetual-motion prelude. Four measured floors -- density, short-note fraction, coverage, and
    no held note (nothing >= half the bar) -- and a cell failing any one is not a prelude figure.
    See the constants above for the grounding."""
    return (cell_density(cell) >= _PRELUDE_MIN_DENSITY
            and cell_short_fraction(cell) >= _PRELUDE_MIN_SHORT_FRACTION
            and cell.coverage >= _PRELUDE_MIN_COVERAGE
            and cell_longest_note_fraction(cell) < _PRELUDE_HELD_NOTE_BAR_FRACTION)
