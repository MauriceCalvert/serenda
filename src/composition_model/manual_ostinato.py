"""A tonic pedal ostinato beneath a changing manual line."""

from fractions import Fraction
from itertools import accumulate

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_opening import chord_stack
from composition_model.manual_pedal_theme import chordal_contour, contour_run
from theory.harmony_scale import parse_key

_EIGHTH, _QUARTER, _HALF = Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)
_SIXTEENTH = Fraction(1, 16)
# Dissonant bass intervals are left to the suspension operation. Both octaves
# of the pedal have the same pitch class and therefore the same consonances.
_CONSONANCES = frozenset({0, 3, 4, 7, 8, 9})


def _pedal(*, cell: GestureCell, slot: HarmonicSlot, tonic: int, scoring: Scoring, part: int) -> Line:
    """Keep a short rhythm from the head and articulate the home tonic at two octaves."""
    rhythm = tuple(min(_QUARTER, max(_EIGHTH, d)) for d in cell.durations[:2])
    rhythm += (slot.end - slot.start - sum(rhythm, Fraction(0)),)
    octave = PIECE_OCTAVE_SEMITONES
    root = 3 * octave + tonic
    pitches = (root, root + octave, root)
    instrument = scoring.assignments[part]
    assert all(instrument.sounding_low <= pitch <= instrument.sounding_high for pitch in pitches), (
        f"{slot.local_key}: pedal ostinato {pitches} exceeds {instrument.name}'s compass")
    onsets = tuple(accumulate(rhythm, initial=slot.start))[:-1]
    return tuple(zip(onsets, rhythm, pitches, strict=True))


def ostinato_bar(*, slot: HarmonicSlot, cell: GestureCell, parts: SectionParts, scoring: Scoring) -> dict[int, Line]:
    """Keep the bass figure exact while the upper line follows the planned chord."""
    tonic = parse_key(slot.local_key)[0]
    chord = chord_stack(slot, 4)
    assert all((pitch - tonic) % PIECE_OCTAVE_SEMITONES in _CONSONANCES for pitch in chord), (
        f"{slot.local_key} {slot.numeral}: manual chord {chord} must be consonant against the tonic pedal")
    run = contour_run(onset=slot.start, chord=chord, contour=chordal_contour(cell),
                      reply=slot.root_pc != tonic, rhythm=(_SIXTEENTH,) * int(_HALF / _SIXTEENTH))
    settle = (slot.start + _HALF, slot.end - slot.start - _HALF, chord[1])
    return {parts.lead: run + (settle,),
            parts.foundation: _pedal(cell=cell, slot=slot, tonic=tonic, scoring=scoring, part=parts.foundation)}
