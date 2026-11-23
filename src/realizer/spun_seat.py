"""The draw-time gate that predicts a spun span's seat without throwing (#0163).

Split out of spun_gesture (M008). Seating is one responsibility with two faces that must never
drift apart (A007): ``register.support_seat.figure_seat`` is the THROWING seat fill 1 takes
each runner window (moved there at prelude_voices.md S10, S1.0 C10, so the planner reads the same
rule), and ``cell_seats_spans`` is the NON-throwing prediction the planner's draw asks first --
so a cell whose reach cannot fit the figure voice's compass in some key/degree is rejected at the
DRAW (L021) rather than aborting at render. They share one budget function (``fig_seat_window``),
which is what makes the prediction exact rather than approximate.

Determinism (A005): integer arithmetic over the drawn cell, the grid and the scoring.
"""

from collections.abc import Callable
from fractions import Fraction

from common.domain import FigurationSpec, GestureCell, HarmonicGrid, Instrument, Scoring
from register.chord_window import bar_windows
from register.seat_window import cell_reach, fig_seat_window
from register.skeleton import voice_base_fits
from theory.cell_attack import attacks_at


def cell_seats_spans(
    *,
    cell: GestureCell,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    bar_length: Fraction,
    on_refusal: Callable[[tuple[int, str]], None] | None = None,
) -> bool:
    """True iff *cell*'s figure seat is born in compass for EVERY chord window of every bar of
    every spun span -- the exact, NON-throwing prediction of the figure seat (``figure_seat`` ->
    ``voice_base_pos``), over the real grid and scoring, the figure on each span's lead part (its owner part,
    the runner the texture plan will seat; the parts core's K5). The draw-time gate (#0163): the
    device_schedule model picks the top-ranked kopfmotiv whose cell passes this, so a cell whose
    down-reach cannot fit the figure voice's narrow compass in some key/degree is never chosen --
    fixing feasibility at the DRAW (L021), not aborting render. Non-spun specs (the head-descent
    intro carries no ``spun_cell``) do not use this seat and are skipped.

    Where the half-bar clock splits a bar (prelude_break_plan.md S5.3 B3) the second window's chord
    must seat too, and the cell must ATTACK at the window's start, where the figure re-seats onto
    the new chord: a cell holding one note across the half would carry the old chord's tone into
    the new one (2 of the 16 4/4 pool cells; `theory.cell_attack`, the rule the panel transforms and the
    relief gate read too). A bar the harmony holds is one window from the barline, so a bar-clock piece
    is gated exactly as before."""
    up, down = cell_reach(cell.intervals)
    for spec in figurations:
        if spec.spun_cell is None:
            continue
        assert spec.lead_part is not None, (
            f"spun span at bar {spec.start_bar} names no lead part, so no part carries its figure: the draw-time "
            f"seat gate reads the span's owner part (a Form with an owner schedule names one per span)")
        fig_inst: Instrument = scoring.assignments[spec.lead_part]
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            for window in bar_windows(bar=bar, bar_length=bar_length, grid=harmonic_grid):
                max_offset, seat_low, seat_high = fig_seat_window(
                    fig_inst=fig_inst, up=up, down=down, root_frame=(window.slot, spec.from_key))
                if not voice_base_fits(
                    slot=window.slot, frame_key=spec.from_key,
                    max_offset=max_offset, inst_low=seat_low, inst_high=seat_high,
                ):
                    if on_refusal is not None:
                        on_refusal((up + down, f"bar {bar}, {fig_inst.name}, {window.slot.local_key} "
                                    f"{window.slot.numeral}: no root octave for reach {up} up, {down} down "
                                    f"with floor {seat_low} and roof {seat_high}"))
                    return False
                if not attacks_at(cell=cell, offset=window.win_start - (bar - 1) * bar_length):
                    if on_refusal is not None:
                        on_refusal((up + down, f"bar {bar} at {window.win_start}: no figure attack at the chord change"))
                    return False
    return True
