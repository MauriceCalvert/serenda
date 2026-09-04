# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units; work is in GRID CELLS (window.unit each)

"""Spin operators -- the small-motion Fortspinnung verbs (sg_engaging_subjects_solution.md 4.2 step 2).

Each is currency-drawn from the mined figures (gesture_figure) and run-capped by the figure's
notes-per-run band; a note is a (pitch_level, cells) pair the caller converts to a duration. The SHAPE
verbs that make a leap/triadic head GO somewhere (leap_fill, arpeggio) are gesture_shape's.

* `sequence` -- restate the cell transposed DOWN by a fixed diatonic step per restatement (a
  bounded fixed-transposition descent, NOT a step-link from the last note: a step-link makes a
  rising cell climb its ambitus away, the probe's arpeggio defect).
* `decorate` -- a neighbour oscillation about a chord-tone axis, starting ON the neighbour so it
  never repeats the incoming note; it bounds the register and breaks the mechanical restatement.
"""
import random
from fractions import Fraction

Note = tuple[int, int]   # (pitch_level, cells)


def cells_for(den: int, unit: Fraction) -> int:
    """The cell-count of a 1/den note on the window grid; asserts it sits on the grid."""
    value = Fraction(1, den) / unit
    assert value.denominator == 1, f"currency 1/{den} is off the {unit} grid"
    return int(value)


class Currency:
    """A run-capped note-value draw: each `next_cells()` draws a value from the mined currency,
    forcing a different value once a same-value run reaches the figure's notes-per-run high, so a
    single value never walls into a run longer than the corpus."""

    def __init__(self, currency: dict[int, float], unit: Fraction,
                 run_band: tuple[int, int], rng: random.Random) -> None:
        assert currency, "empty currency"
        # keep only ON-GRID note values for this window (drop the mined 1/32, 1/64 ornaments a
        # 1/16 grid cannot seat); renormalisation is implicit in the weighted draw.
        self._weight = {d: w for d, w in currency.items()
                        if (Fraction(1, d) / unit).denominator == 1}
        assert self._weight, f"no on-grid currency value for unit {unit}"
        self._dens = list(self._weight)
        self._unit = unit
        self._hi = run_band[1]
        self._rng = rng
        self._val: int | None = None
        self._run = 0

    def _draw(self, dens: list[int]) -> int:
        den = self._rng.choices(dens, weights=[self._weight[d] for d in dens])[0]
        return cells_for(den, self._unit)

    def next_cells(self) -> int:
        cells = self._draw(self._dens)
        if cells == self._val and self._run >= self._hi:
            alt = [d for d in self._dens if cells_for(d, self._unit) != cells]
            if alt:
                cells = self._draw(alt)
        self._run = self._run + 1 if cells == self._val else 1
        self._val = cells
        return cells


def sequence(cell: list[int], *, seq_step: int, reps: int,
             currency: Currency, budget_cells: int) -> list[Note]:
    """`reps` restatements of the head cell, restatement r seated a fixed seq_step*r below the
    head's start (bounded descent). Per-note cells run-capped from the currency; stops before
    exceeding budget_cells."""
    out: list[Note] = []
    used = 0
    for r in range(1, reps + 1):
        levels = [-seq_step * r]
        for interval in cell:
            levels.append(levels[-1] + interval)
        seg = [(pl, currency.next_cells()) for pl in levels]
        if used + sum(c for _, c in seg) > budget_cells:
            break
        out.extend(seg)
        used += sum(c for _, c in seg)
    return out


def decorate(axis_pl: int, *, currency: Currency, budget_cells: int) -> list[Note]:
    """A neighbour oscillation about *axis_pl*: neighbour, axis, neighbour, axis ... starting on
    the neighbour so the first decorated note never repeats the incoming axis tone, and flipping
    the neighbour above/below each time. Fills up to budget_cells. State toggles (not an index
    modulus) carry the alternation, so no slot-index arithmetic selects a pitch (L028)."""
    out: list[Note] = []
    used = 0
    on_axis = False   # start on the neighbour
    above = True
    while used < budget_cells:
        cells = currency.next_cells()
        if used + cells > budget_cells:
            break
        if on_axis:
            pitch_level = axis_pl
        else:
            pitch_level = axis_pl + (1 if above else -1)
            above = not above
        on_axis = not on_axis
        out.append((pitch_level, cells))
        used += cells
    return out
