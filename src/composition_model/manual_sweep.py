"""Plan a continuous organ sweep through register targets."""

from fractions import Fraction
from itertools import accumulate

from common.domain import GestureCell, HarmonicSlot, Instrument
from common.domain_chordal import Line
from composition_model.manual_pedal_opening import PEDAL_HEAD_ATTACKS, PEDAL_PULSE, spell_run_bar, turn_run
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key

_UNIT = Fraction(1, 16)
_LANDING = Fraction(1, 4)
_REITERATION = (Fraction(1, 8), _UNIT, _UNIT)
# R6, BWV 564: a rise out of the call, a long fall, then another ascent
# and a return in the low register to give the pedal the floor.


def reiterate_head(cell: GestureCell) -> GestureCell:
    """Lead into the subject head with short attacks on its first pitch."""
    prefix = _REITERATION if cell.intervals[0] <= 0 else _REITERATION[::-1]
    return GestureCell(intervals=(0,) * len(prefix) + cell.intervals, durations=prefix + cell.durations)


def trill_head(cell: GestureCell) -> GestureCell:
    """Alternate principal and upper neighbour, then release onto the head."""
    alternation = (1, -1, 1, -1)
    return GestureCell(intervals=alternation + cell.intervals, durations=(_UNIT,) * len(alternation) + cell.durations)


def _bars(*, cell: GestureCell, degree: int, targets: tuple[int, ...],
          pulse: Fraction, pedal: bool) -> tuple[tuple[tuple[int, Fraction], ...], ...]:
    head = tuple(zip(accumulate(cell.intervals, initial=degree - 1), cell.durations, strict=True))
    current = head[-1][0]
    bars = []
    for index, target in enumerate(targets):
        opening = head if index == 0 else ()
        ending = index == len(targets) - 1
        room = 1 - sum((length for _, length in opening), Fraction(0))
        hold = ending or (pedal and index > 0 and abs(target - current) < room / pulse)
        tail = _LANDING if hold else pulse
        attacks = (room - tail + pulse) / pulse
        assert attacks.denominator == 1, f"organ sweep length {room} does not tile in {pulse} notes"
        positions = turn_run(current=current, target=target, attacks=int(attacks))
        durations = (pulse,) * (len(positions) - 1) + (tail,)
        bars.append(opening + tuple(zip(positions, durations, strict=True)))
        current = positions[-1]
    return tuple(bars)


def sweep_opening(*, cell: GestureCell, degree: int, slots: tuple[HarmonicSlot, ...],
                  instrument: Instrument, targets: tuple[int, ...], pedal: bool = False) -> tuple[Line, ...]:
    """One continuous, register-spanning line. The pedal may broaden intermediate turns."""
    pulse, octaves = (PEDAL_PULSE, (2, 3)) if pedal else (_UNIT, (4, 3, 5))
    if pedal:
        intervals = cell.intervals[:PEDAL_HEAD_ATTACKS - 1]
        cell = GestureCell(intervals=intervals, durations=(_LANDING,) + (pulse,) * len(intervals))
    bars = _bars(cell=cell, degree=degree, targets=targets, pulse=pulse, pedal=pedal)
    tonic, mode = parse_key(slots[0].local_key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    for octave in octaves:
        lines = tuple(spell_run_bar(bar=bar, slot=slot, octave=octave, tonic=tonic, scale=scale)
                      for bar, slot in zip(bars, slots, strict=True))
        if all(instrument.sounding_low <= pitch <= instrument.sounding_high
               for line in lines for _, _, pitch in line):
            return lines
    assert False, f"the continuous organ opening cannot fit {instrument.name} in {slots[0].local_key}"
