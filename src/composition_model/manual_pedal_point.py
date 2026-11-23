"""Plan a held tonic under accelerating manual broken chords."""

from fractions import Fraction
from itertools import accumulate

from common.domain import GestureCell, HarmonicSlot, Instrument, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_opening import chord_stack
from composition_model.manual_pedal_theme import chordal_contour
from theory.stack_seat import octave_shifts_in_compass

TONIC_PEDAL_BARS = 2
_EIGHTH = Fraction(1, 8)
_SIXTEENTH = Fraction(1, 16)
_PEDAL_OCTAVE = 2
_LOWER_MANUAL_OCTAVE = 3
_UPPER_MANUAL_OCTAVE = 4
_HEAD_ATTACKS = 3
_OPENING_RHYTHM = (_EIGHTH,) * 8
_RUNNING_RHYTHM = (_EIGHTH,) * 3 + (_SIXTEENTH,) * 4 + (_EIGHTH,) * 3


def _arpeggiation(*, slot: HarmonicSlot, cell: GestureCell, target: int, index: int) -> Line:
    rhythm = _OPENING_RHYTHM if index == 0 else _RUNNING_RHYTHM
    ladder = chord_stack(slot, _LOWER_MANUAL_OCTAVE) + chord_stack(slot, _UPPER_MANUAL_OCTAVE)
    if target < 0:
        ladder = ladder[::-1]
    head = tuple(ladder[rung] for rung in chordal_contour(cell)[:_HEAD_ATTACKS])
    flight = head + ladder[_HEAD_ATTACKS - 1:] + ladder[-2::-1]
    return tuple(zip(accumulate(rhythm[:-1], initial=slot.start), rhythm, flight[:len(rhythm)], strict=True))


def _seat(line: Line, instrument: Instrument) -> Line:
    """Choose the closest playable octave for the complete figure or pedal."""
    shifts = octave_shifts_in_compass(pitches=[pitch for _, _, pitch in line],
                                     compass=(instrument.sounding_low, instrument.sounding_high))
    assert shifts, f"The complete opening gesture does not fit {instrument.name}."
    shift = min(shifts, key=lambda step: (abs(step), step))
    return tuple((onset, duration, pitch + shift) for onset, duration, pitch in line)


def arpeggiation_bar(
    *, slot: HarmonicSlot, index: int, parts: SectionParts, cell: GestureCell, target: int, pedal: bool, scoring: Scoring,
) -> dict[int, Line]:
    lead = _seat(_arpeggiation(slot=slot, cell=cell, target=target, index=index), scoring.assignments[parts.lead])
    if not pedal or index != 0:
        return {parts.lead: lead}
    tonic = chord_stack(slot, _PEDAL_OCTAVE)[0]
    held = _seat(((slot.start, Fraction(TONIC_PEDAL_BARS), tonic),), scoring.assignments[parts.foundation])
    return {parts.lead: lead, parts.foundation: held}
