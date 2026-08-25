"""Prelude-figure SUITABILITY -- a selection over the mined invariant cells (`extract_cell_vocab`).

The mine admits a movement's invariant cell only where the source STATED it in >= 8 distinct bars
(a genuine tiling figure, not a flourish). This module is the second, lighter gate on top of that:
a PRELUDE figure is one that **pervades** its source and does not **stall** on one held note. It is
otherwise currency-AGNOSTIC -- an 8th-flowing figure is as much a prelude figure as a 16th one.

**Corpus-grounded floors (finding 0330, operator ruling 2026-08-25).** The previous floors were
calibrated to four perpetual-16th exemplars (846/847/850/872) -- a `density >= 8` and a
`short_fraction (<=1/16) >= 0.6` -- and measured against the 46 real prelude invariant cells
(`data/mined/preludes/cell_vocabulary.yaml`) they admitted only 13, rejecting **33 of 46 genuine
Bach prelude figures**, the 8th-governed ones (539, 862, 875, 930, 939, 999 ...) among them. Since a
THIRD of real prelude figures run in eighths (16th 23 / 8th 15 / qtr 7 / 32nd 1), those floors were
not fact -- they manufactured the 16th monoculture finding 0330 indicts. They are replaced by floors
re-derived from that fact table:

- `density >= 3` notes/bar -- the corpus MINIMUM (median 6); a figure has more than a note a beat, and
  this rejects only a degenerate 2-note fragment. It is NOT a currency filter (an 8th figure at 6
  notes/bar clears it).
- **short_fraction is DROPPED** -- it WAS the bias (8th figures score 0 by nature) and discriminates
  nothing a real prelude cares about.
- `coverage >= 0.15` -- the figure PERVADES its source. Unchanged: this was the operator's floor, not
  the exemplar calibration, and the fact table (p10 0.14, median 0.25) bears it out.
- `longest_note < 0.75` of the bar -- the figure does not STALL on one note. Relaxed from 0.5 (which
  rejected 999, the C-minor Little Prelude, at 0.67) to just above the corpus maximum (0.67), so every
  real prelude figure survives while a genuine held-note melisma (>= 3/4 bar on one note) is refused.
- `finest note >= 1/16` -- the figure lands on the 1/16 COMPOSE GRID (operator ruling 2026-08-25:
  "our compose grid is 1/16"). A cell carrying a 1/32 has no place on that grid, so it is refused here
  rather than clamped downstream; this is why the currency axis targets only {8th, 16th}.

The audition is the final gate; these are documented SELECTION thresholds, not a hidden tuning.
"""
from __future__ import annotations

from fractions import Fraction

from analysis.device.extract_cell_vocab import MinedCell

# A figure has more than a note a beat; the corpus minimum density across the 46 real prelude cells
# is 3 (median 6). This is a junk-fragment guard, NOT a currency floor -- it must not select against
# the slower governing currencies a prelude legitimately runs in (finding 0330).
_PRELUDE_MIN_DENSITY: float = 3.0
_PRELUDE_MIN_COVERAGE: float = 0.15         # the figure must pervade >= this share of its source
# A prelude figure RUNS; it does not pause. A single note holding 3/4 of the bar or more is a rest in
# the motion (a chorale/adagio melisma), not part of the figure. The floor sits just above the corpus
# maximum (0.67, BWV 999) so every real prelude figure survives and only a genuine stall is refused
# (finding 0330, operator ruling 2026-08-25 -- was 1/2, which rejected 999).
_PRELUDE_HELD_NOTE_BAR_FRACTION: Fraction = Fraction(3, 4)
# The 1/16 compose grid (operator ruling 2026-08-25): a figure's finest note must be engraveable on
# it, so a cell carrying anything finer than a sixteenth is refused here rather than clamped later.
_PRELUDE_FINEST_NOTE: Fraction = Fraction(1, 16)


def cell_bar_length(cell: MinedCell) -> Fraction:
    """The source metre's bar length in whole-note units, from `MinedCell.metre` ('4/4' -> 1)."""
    num, den = (int(x) for x in cell.metre.split("/"))
    return Fraction(num, den)


def cell_density(cell: MinedCell) -> float:
    """Notes per bar of the cell's statement -- how fast the figure runs, metre-independent."""
    span: Fraction = sum(cell.durations, Fraction(0))
    assert span > 0, f"cell {cell.catalog_number}/{cell.ordinal} has a zero-span statement"
    return float(len(cell.durations) * cell_bar_length(cell) / span)


def cell_longest_note_fraction(cell: MinedCell) -> Fraction:
    """The longest note as a fraction of the bar -- how far the figure pauses on one note."""
    return max(cell.durations) / cell_bar_length(cell)


def is_prelude_suitable(cell: MinedCell) -> bool:
    """A running figure that pervades its source, at ANY governing currency: the subset of mined cells
    fit to tile a prelude. Three corpus-grounded floors -- a light density (it is a figure), coverage
    (it pervades), and no held note (nothing >= 3/4 the bar) -- and a cell failing any one is not a
    prelude figure. Currency-agnostic by design: see the module docstring for the grounding."""
    return (cell_density(cell) >= _PRELUDE_MIN_DENSITY
            and cell.coverage >= _PRELUDE_MIN_COVERAGE
            and cell_longest_note_fraction(cell) < _PRELUDE_HELD_NOTE_BAR_FRACTION
            and min(cell.durations) >= _PRELUDE_FINEST_NOTE)
