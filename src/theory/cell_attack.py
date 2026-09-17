"""Where a tiled figure cell ATTACKS -- the rhythm fact the half-bar clock's re-seat rule reads.

Where the harmony changes inside a bar (the half-bar clock, prelude_break_plan.md S5.3 B3) the running
figure re-seats onto the new chord at the chord window's start, so it must ATTACK there: a cell holding
one note across the change carries the old chord's tone into the new one, and a window it never attacks
at all hands every second voice an empty figure. One rule, read wherever a cell is chosen or transformed
for a bar -- the seat gate on the drawn cell (`realizer.spun_seat.cell_seats_spans`), a panel's diminution
or augmentation (`composition_model.device_schedule_seat`), and a relief bar's breath
(`planner.relief_schedule`) -- so the three cannot disagree about the same bar.

A cell tiles from the BARLINE (`realizer.spun_cell.spin_bar_figure`), so an offset attacks when it falls on
a note start of the statement it lands in. A statement longer than the bar (an augmented cell) is truncated
at the bar line, which the same test reads correctly: the offset is then inside the first statement.
"""
from fractions import Fraction

from common.domain import GestureCell, HarmonicGrid


def attacks_at(*, cell: GestureCell, offset: Fraction) -> bool:
    """Whether *cell*, tiled from the barline, attacks a note *offset* whole notes into the bar."""
    span: Fraction = sum(cell.durations, Fraction(0))
    assert span > 0, f"a cell with no duration attacks nowhere: {cell.durations}"
    starts: set[Fraction] = {sum(cell.durations[:k], Fraction(0)) for k in range(len(cell.durations))}
    return offset % span in starts  # lawcheck: L028 whole-note offset folded by the whole-note cell span, one unit


def attacks_every_chord(*, cell: GestureCell, bar: int, bar_length: Fraction, grid: HarmonicGrid) -> bool:
    """Whether *cell* attacks the start of every chord window of 1-based *bar*: each grid slot overlapping
    the bar, clipped to it (`realizer.realize_window.bar_windows`). A bar holding one chord has one window,
    from the barline, which every cell attacks."""
    bar_start: Fraction = (bar - 1) * bar_length
    bar_end: Fraction = bar * bar_length
    return all(
        attacks_at(cell=cell, offset=max(slot.start, bar_start) - bar_start)
        for slot in grid.slots if slot.start < bar_end and slot.end > bar_start)
