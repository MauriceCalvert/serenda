"""Seat GEOMETRY: how much compass a tiled cell needs, and where it may sit.

Moved out of `figuration_spun_seat` at T2. The rest of that module is note-making and
relocates to `src/realizer/` at T8 (D2); these two are geometry, and `planner/
figure_register_trajectory.py` reads them -- so leaving them behind would have made the
PLANNER import the executor, which is the coupling T2 exists to dissolve (#0229).

A MOVE, not a copy: the origin imports them from here. Two homes for one musical fact is
A007, and a seat budget that drifted between the gate and the render is exactly the drift
`_fig_seat_window` was written to prevent.
"""
from __future__ import annotations

from common.domain import Instrument

# Diatonic-step headroom beyond the cell's bare reach: the strong/skip snap can round
# a note up to the next triad member (~a third) past its literal position, so the seat
# reserves this cushion or the snapped note would overshoot the compass. The seat only
# has to fit the ROOT anchor's cell (rotation_anchors keeps every rotated anchor's cell
# in compass itself), so this stays small and the seating window stays wide.
_REACH_CUSHION: int = 2


def cell_reach(intervals: tuple[int, ...]) -> tuple[int, int]:
    """The cell's (up, down) diatonic reach from its anchor -- the running sum's range.
    The seat reserves both so the whole tiled cell is born in the instrument compass."""
    prefix: int = 0
    up: int = 0
    down: int = 0
    for iv in intervals:
        prefix += iv
        up = max(up, prefix)
        down = min(down, prefix)
    return up, -down


def fig_seat_window(*, fig_inst: Instrument, up: int, down: int) -> tuple[int, int, int]:
    """The born-in-compass budget the spun figure seat reserves for a cell of reach
    (*up*, *down*) on *fig_inst*: (max_offset above the root, a raised floor reserving the
    down-reach in semitones, inst_high). Shared by the THROWING seat (``_bar_bases``) and the
    draw-time seatability gate (``cell_seats_spans``) so the gate predicts the render seat
    exactly and the two can never drift (A007).

    THE FLOOR IS THE BOTTOM KEY, deliberately (#0244). Reserving from
    ``Instrument.planning_low()`` instead -- the tessitura floor that `periodic`,
    `periodic_arioso`, `episode_planner_register`, `render_knots_build`,
    `render_repetition_lines` and `exordium_span_register` all budget against -- was BUILT and
    MEASURED twice, and refused both times. On the harpsichord's left hand ([29, 65],
    ``tessitura_low`` 41) it lifts the seat floor to 59 against a bass figure whose target is
    52 and spawns an unprepared strong-beat dissonance on the first run; reaching the same
    height through the register TARGET instead (the span-centred seat) composes cleanly but
    turns the bass-led carrier swap into a TENOR, which the blind ear rejected -- "the section
    has no foundation" (Bob, 2026-08-01, #0244).

    This budget exists so the cell cannot fall off the KEYBOARD, which is a physical bound.
    Where the line LIVES is the register target's business, and the ear's answer for a
    bass-led spun figure is that it lives IN THE BASS.
    """
    return (
        up + _REACH_CUSHION,
        fig_inst.sounding_low + 2 * (down + _REACH_CUSHION),
        fig_inst.sounding_high,
    )
