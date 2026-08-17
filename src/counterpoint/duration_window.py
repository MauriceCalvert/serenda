# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Corpus-grounded fractional-relation duration model (design S3).

The legal duration set is a pure function of two parameters plus the metre:

    legal_durations(longest, ratiospan):
        shortest = longest * ratiospan          # the grid unit = the shortest note
        return [k * shortest for k in 1 .. (longest / shortest)]

The two parameters are CORPUS FACTS, not authored numbers. Over 43,793 mined
subject themes (canonical.db tTheme, subject_gate_and_pick.md S8) the note-value
mix is 46% 1/16, 31% 1/8, 8.7% 1/4, 2.1% 1/2, nothing shorter than 1/16, minims
rare and positional. So (longest=1/4, ratiospan=1/4) -> shortest 1/16, grid 1/16,
legal {1/16, 1/8, 3/16, 1/4} is the corpus window: it covers ~86% of subject note
values and excludes the off-grid 3/32 and the 1/32 Bach never writes in a subject.
This replaces the authored CS_MIN_NOTE_DURATION floor -- the grid FALLS OUT of the
corpus, it is not asserted.
"""

from dataclasses import dataclass
from fractions import Fraction

# The corpus note-value mix (subject_gate_and_pick.md S8, 43,793 tTheme rows).
# Measured, not authored -- kept as the provenance for the default window below.
CORPUS_NOTE_VALUE_SHARE: dict[Fraction, float] = {
    Fraction(1, 16): 0.46,
    Fraction(1, 8): 0.31,
    Fraction(1, 4): 0.087,
    Fraction(1, 2): 0.021,
}

# The default corpus window: longest a crotchet, shortest a semiquaver. Drawn
# per D018 when the minim opening is wanted (longest mostly 1/4, occasionally
# 1/2); a fixed 1/4 is the deliberate corpus-informed exclusion of the minim
# opening (design S3).
DEFAULT_LONGEST: Fraction = Fraction(1, 4)
DEFAULT_RATIOSPAN: Fraction = Fraction(1, 4)


@dataclass(frozen=True)
class DurationWindow:
    """The legal duration set for a solve, as corpus-grounded fractional relations.

    `unit` is the grid cell (the shortest note); `max_cells` is the longest note in
    cells. Both voices draw from `cell_counts` with no further restriction -- rhythm
    is a relation, not a floor/cap/density rule.
    """
    longest: Fraction
    ratiospan: Fraction

    @property
    def unit(self) -> Fraction:
        """The grid cell = the shortest legal note = longest * ratiospan."""
        return self.longest * self.ratiospan

    @property
    def max_cells(self) -> int:
        """The longest note measured in grid cells = longest / shortest = 1/ratiospan."""
        ratio: Fraction = self.longest / self.unit
        assert ratio.denominator == 1, (
            f"duration window ({self.longest}, {self.ratiospan}) is off-grid: "
            f"longest/shortest = {ratio} is not integral. Pick a ratiospan that "
            f"divides the longest an integral number of times."
        )
        return int(ratio)

    @property
    def cell_counts(self) -> tuple[int, ...]:
        """The legal note lengths in cells: 1 .. max_cells. Always contiguous from 1,
        because legal = [k*shortest for k in 1..(longest/shortest)]; a gap of any
        length in this range is legal, which is why the grid gap constraint reduces
        to a single sustain-run cap (design S3 / model_grid)."""
        return tuple(range(1, self.max_cells + 1))

    @property
    def legal_durations(self) -> tuple[Fraction, ...]:
        """The legal note durations in whole-note units."""
        return tuple(k * self.unit for k in self.cell_counts)


def default_window() -> DurationWindow:
    """The corpus default window (1/4, 1/4) -> grid 1/16, legal {1/16..1/4}."""
    return DurationWindow(longest=DEFAULT_LONGEST, ratiospan=DEFAULT_RATIOSPAN)
