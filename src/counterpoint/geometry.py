# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Fixed-cell-grid geometry derived from a solve frame (design S5).

The grid unit is the shortest legal duration. Every law is a per-cell / per-
transition constraint over this grid, so the geometry (how many cells, which are
strong beats, which are beats, which harmonic slot each falls in) is computed once and
shared. Onset 0 is the frame's bar line (a SolveFrame has no anacrusis), so a cell's
onset `unit * c` is already phased to the bar and both beat tests read it directly.
"""

from dataclasses import dataclass
from fractions import Fraction

from theory.metre import is_strong_beat_onset
from theory.metre_beats import is_beat_onset

from counterpoint.frame import SolveFrame


@dataclass(frozen=True)
class CellGeometry:
    """Per-cell facts for a solve. Cell c spans [c*unit, (c+1)*unit)."""
    n_cells: int
    unit: Fraction
    cells_per_bar: int
    strong: tuple[bool, ...]        # strong[c]: c's onset is a metrical strong beat
    beat: tuple[bool, ...]          # beat[c]: c's onset is a beat (theory.metre_beats, W4)
    slot_ix: tuple[int, ...]        # slot_ix[c]: index into frame.slots for cell c

    def onset(self, cell: int) -> Fraction:
        return self.unit * cell


def cell_geometry(frame: SolveFrame) -> CellGeometry:
    """Derive the cell grid from the frame. Asserts the window divides the span and
    the skeleton covers every cell -- a subject law is only as sound as the grid it
    is evaluated on."""
    unit: Fraction = frame.window.unit
    span_cells: Fraction = frame.span_end / unit
    assert span_cells.denominator == 1, (
        f"grid unit {unit} does not divide the {frame.n_bars}-bar span "
        f"{frame.span_end}: {span_cells} cells is non-integral"
    )
    n_cells: int = int(span_cells)
    cells_per_bar_f: Fraction = frame.bar_length / unit
    assert cells_per_bar_f.denominator == 1, (
        f"grid unit {unit} does not divide the bar {frame.bar_length}"
    )
    strong: list[bool] = []
    beat: list[bool] = []
    slot_ix: list[int] = []
    for c in range(n_cells):
        onset: Fraction = unit * c
        strong.append(is_strong_beat_onset(onset=onset, metre=frame.metre))
        beat.append(is_beat_onset(onset=onset, metre=frame.metre))
        slot_ix.append(_slot_index_at(frame=frame, onset=onset))
    return CellGeometry(
        n_cells=n_cells, unit=unit, cells_per_bar=int(cells_per_bar_f),
        strong=tuple(strong), beat=tuple(beat), slot_ix=tuple(slot_ix),
    )


def _slot_index_at(frame: SolveFrame, onset: Fraction) -> int:
    """Index of the slot covering *onset*. Throws if the skeleton has a hole -- an
    uncovered cell has no key to spell against, which is a caller bug, not a default."""
    for i, slot in enumerate(frame.slots):
        if slot.start <= onset < slot.end:
            return i
    assert False, (
        f"harmonic skeleton does not cover cell onset {onset}: slots span "
        f"[{frame.slots[0].start}, {frame.slots[-1].end}). Fix the skeleton builder."
    )
