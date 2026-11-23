"""Seat GEOMETRY: how much compass a tiled cell needs, and where it may sit.

Moved out of `spun_seat` at T2. The rest of that module is note-making and
relocates to `src/realizer/` at T8 (D2); these two are geometry, and `planner/
figure_register_trajectory.py` reads them -- so leaving them behind would have made the
PLANNER import the executor, which is the coupling T2 exists to dissolve (#0229).

A MOVE, not a copy: the origin imports them from here. Two homes for one musical fact is
A007, and a seat budget that drifted between the gate and the render is exactly the drift
`_fig_seat_window` was written to prevent.
"""
from __future__ import annotations

from common.constants import CHROMATIC_RAISE_SEMITONES
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import HarmonicSlot, Instrument
from register.chord_snap import chord_snap_offsets, snap_to_chord_tone
from register.skeleton import key_pos_midi, root_degree_in_frame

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


def fig_seat_window(*, fig_inst: Instrument, up: int, down: int,
                    root_frame: tuple[HarmonicSlot, str] | None = None) -> tuple[int, int, int]:
    """The born-in-compass budget the spun figure seat reserves for a cell of reach
    (*up*, *down*) on *fig_inst*: (max_offset above the root, a raised floor reserving the
    down-reach in semitones, inst_high). Shared by the THROWING seat (``figure_seat``) and the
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

    **THE CEILING RESERVES THE CHROMATIC RAISE** (#0360). It used to be the bare
    ``sounding_high``, and that was the one bound this function did not reason about -- three
    paragraphs go to the floor and the top was a constant. A figure seated on the very top key
    is legal by reach; if the slot then declares that note's pitch class RAISED, emission spells
    it a semitone up and it leaves the instrument, which `range_guard` rejects as a
    born-in-compass bug (measured: prelude Bb/1005 seated F6 = 89, the harpsichord's top key,
    and the slot raised it to 90).

    Before the root and chord are known, both reserves are conservative. A concrete figure
    window measures the downward diatonic reach in its frame and uses the slot's declared
    raises to reserve the ceiling only when the highest key itself would be raised. A
    melodic-minor sixth cannot raise that highest key: it would need a higher next pitch.
    """
    down_steps = down + _REACH_CUSHION
    low, high = fig_inst.sounding_low, fig_inst.sounding_high
    if root_frame is None:
        return up + _REACH_CUSHION, low + 2 * down_steps, high - CHROMATIC_RAISE_SEMITONES
    slot, frame_key = root_frame
    root = root_degree_in_frame(slot=slot, frame_key=frame_key) - 1
    midi = key_pos_midi(key=frame_key)
    ceiling = ceiling_for_slot(slot=slot, high=high, headroom=CHROMATIC_RAISE_SEMITONES)
    chord = chord_snap_offsets(slot=slot, base_pos=root, pos_midi=midi)
    floor = min(root - down, snap_to_chord_tone(pos=root - down, base_pos=root, offsets=chord))
    return up + _REACH_CUSHION, low + midi(root) - midi(floor), ceiling


def ceiling_for_slot(*, slot: HarmonicSlot, high: int, headroom: int) -> int:
    """Reserve a chromatic raise only when the slot can raise the instrument's highest key."""
    raises_top = high % PIECE_OCTAVE_SEMITONES in slot.raised_natural_pcs  # lawcheck: L028 pitch-class identity
    return high - headroom if raises_top else high
