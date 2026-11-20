"""Organ opening processes over the shared subject head."""

from fractions import Fraction
from itertools import accumulate

from common.constants import DIATONIC_DEGREE_COUNT
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Instrument
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_theme import chordal_contour, contour_run, head_line
from planner.cell_transforms import invert_cell
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

_UNIT = Fraction(1, 16)
_LANDING = Fraction(1, 4)
_PEDAL_PULSE = Fraction(1, 8)
_PEDAL_HEAD_ATTACKS = 3
# R6, BWV 564: a rise out of the call, a long fall, then another ascent
# and a return in the low register to give the pedal the floor.


def call_bar(*, onset: Fraction, index: int, slot: HarmonicSlot, degree: int,
             cell: GestureCell, instrument: Instrument) -> Line:
    """Statement, octave echo, inversion over V, then a two-attack fragment."""
    if index == 2:
        cell = invert_cell(cell=cell)
    if index == 3:
        cell = GestureCell(intervals=cell.intervals[:1], durations=cell.durations[:2])
    octaves = (3, 4, 2) if index == 1 else (4, 5, 3)
    degree += 4 if index == 2 else 0
    return head_line(cell=cell, key=slot.local_key, degree=degree, onset=onset, octaves=octaves,
                     instrument=instrument, fragment=index == 2)


def turn_run(*, current: int, target: int, attacks: int) -> tuple[int, ...]:
    """Fill the travel budget with steps, spacing contrary turns through the run."""
    delta = target - current
    distance = abs(delta)
    assert attacks > 0, "an organ run needs space after its opening call"
    # In the first bar the borrowed head can end further from the crest
    # than its available attacks. Let the final step reach only the local crest.
    travel = min(distance, attacks)
    direction = 1 if delta >= 0 else -1
    turns, rest = divmod(attacks - travel, 2)
    steps = attacks - rest
    increments = tuple(
        -direction if (i + 1) * turns // steps > i * turns // steps else direction
        for i in range(steps)
    )
    if rest:
        # Use the leftover attack to rearticulate the arrival.
        increments += (0,)
    return tuple(accumulate(increments, initial=current))[1:]


def _bars(*, cell: GestureCell, degree: int, targets: tuple[int, ...],
          pulse: Fraction) -> tuple[tuple[tuple[int, Fraction], ...], ...]:
    head = tuple(zip(accumulate(cell.intervals, initial=degree - 1), cell.durations, strict=True))
    current = head[-1][0]
    bars = []
    for index, target in enumerate(targets):
        opening = head if index == 0 else ()
        ending = index == len(targets) - 1
        room = 1 - sum((length for _, length in opening), Fraction(0))
        if ending:
            room -= _LANDING - pulse
        attacks = room / pulse
        assert attacks.denominator == 1, f"organ sweep length {room} does not tile in {pulse} notes"
        positions = turn_run(current=current, target=target, attacks=int(attacks))
        durations = (pulse,) * (len(positions) - 1) + (_LANDING if ending else pulse,)
        bars.append(opening + tuple(zip(positions, durations, strict=True)))
        current = positions[-1]
    return tuple(bars)


def sweep_opening(*, cell: GestureCell, degree: int, slots: tuple[HarmonicSlot, ...],
                  instrument: Instrument, targets: tuple[int, ...], pedal: bool = False) -> tuple[Line, ...]:
    """One continuous, register-spanning line. Only its last arrival broadens."""
    pulse, octaves = (_PEDAL_PULSE, (2, 3)) if pedal else (_UNIT, (4, 3, 5))
    if pedal:
        intervals = cell.intervals[:_PEDAL_HEAD_ATTACKS - 1]
        cell = GestureCell(intervals=intervals, durations=(pulse,) * (len(intervals) + 1))
    bars = _bars(cell=cell, degree=degree, targets=targets, pulse=pulse)
    tonic, mode = parse_key(slots[0].local_key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    for octave in octaves:
        lines = tuple(_spell_bar(bar=bar, slot=slot, octave=octave, tonic=tonic, scale=scale)
                      for bar, slot in zip(bars, slots, strict=True))
        if all(instrument.sounding_low <= pitch <= instrument.sounding_high
               for line in lines for _, _, pitch in line):
            return lines
    assert False, f"the continuous organ opening cannot fit {instrument.name} in {slots[0].local_key}"


def _spell_bar(*, bar: tuple[tuple[int, Fraction], ...], slot: HarmonicSlot, octave: int,
               tonic: int, scale: tuple[int, ...]) -> Line:
    onsets = accumulate((duration for _, duration in bar), initial=slot.start)
    pitches = tuple(diatonic_pos_to_midi(pos=octave * DIATONIC_DEGREE_COUNT + degree, root_pc=tonic, scale=scale)
                    for degree, _ in bar)
    return tuple((onset, duration, pitch + (pitch % PIECE_OCTAVE_SEMITONES in slot.raised_natural_pcs))
                 for onset, (_, duration), pitch in zip(onsets, bar, pitches))


def pedal_entrance(*, cell: GestureCell, slot: HarmonicSlot, instrument: Instrument) -> Line:
    """Recast a short head in pedal eighths and run back to its tonic."""
    fragment = tuple(accumulate(cell.intervals[:_PEDAL_HEAD_ATTACKS - 1], initial=0))
    positions = fragment + turn_run(current=fragment[-1], target=0, attacks=int(1 / _PEDAL_PULSE) - len(fragment))
    bar = tuple((position, _PEDAL_PULSE) for position in positions)
    tonic, mode = parse_key(slot.local_key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    for octave in (2, 3):
        line = _spell_bar(bar=bar, slot=slot, octave=octave, tonic=tonic, scale=scale)
        if all(instrument.sounding_low <= pitch <= instrument.sounding_high for _, _, pitch in line):
            return line
    assert False, f"the organ pedal entrance cannot fit {instrument.name} in {slot.local_key}"


def chord_stack(slot: HarmonicSlot, octave: int) -> tuple[int, ...]:
    """A closed triad whose root sits in the planned scientific octave."""
    cycle = PIECE_OCTAVE_SEMITONES
    root = (octave + 1) * cycle + slot.root_pc
    return tuple(sorted(root + (pc - slot.root_pc) % cycle for pc in slot.chord_pcs))


def pedal_reply(*, onset: Fraction, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell) -> dict[int, Line]:
    """The manuals answer the solo feet in close position, then run on."""
    alto, tenor = parts.inner
    middle, upper = chord_stack(slot, 3), chord_stack(slot, 4)
    _, third, fifth = middle
    half = Fraction(1, 2)
    run = contour_run(onset=onset + half, chord=upper, contour=chordal_contour(cell),
                      reply=False, rhythm=(_UNIT,) * int(half / _UNIT))
    return {
        parts.lead: ((onset, half, upper[0]),) + run,
        alto: ((onset, half, fifth),),
        tenor: ((onset, half, third),),
        parts.foundation: ((onset, Fraction(1), chord_stack(slot, 2)[0]),),
    }
