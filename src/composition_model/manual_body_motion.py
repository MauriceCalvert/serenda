"""Continuous subject-shaped passagework and slower support for the organ body."""

from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_handoff_rules import PartRole
from composition_model.manual_pedal_opening import PEDAL_PULSE, chord_stack
from composition_model.manual_pedal_theme import chordal_contour, contour_run

_MANUAL_PULSE = Fraction(1, 16)
_OCTAVES = {PartRole.UPPER: 4, PartRole.INNER: 3, PartRole.LOWER: 3, PartRole.PEDAL: 2}
_SUPPORT_TONES = {PartRole.UPPER: 1, PartRole.INNER: 2, PartRole.LOWER: 1, PartRole.PEDAL: 0}


def body_run(
    *, slot: HarmonicSlot, cell: GestureCell, lead: PartRole, companions: tuple[PartRole, ...],
    parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """Carry a running model across a full slot and change its register at mid-bar."""
    roles = dict(zip(PartRole, (parts.lead, *parts.inner, parts.foundation), strict=True))
    chord = chord_stack(slot, _OCTAVES[lead])
    compass = scoring.assignments[roles[lead]]
    lift = PIECE_OCTAVE_SEMITONES
    reach = tuple(pitch + lift for pitch in chord)
    crest = reach if reach[-1] <= compass.sounding_high else chord
    pulse = PEDAL_PULSE if lead is PartRole.PEDAL else _MANUAL_PULSE
    half = (slot.end - slot.start) / 2
    ticks = half / pulse
    assert ticks.denominator == 1, f"organ body pulse {pulse} must divide half the harmonic slot"
    rhythm = (pulse,) * int(ticks)
    contour = chordal_contour(cell)
    first = contour_run(onset=slot.start, chord=chord, contour=contour, reply=False, rhythm=rhythm)
    second = contour_run(onset=slot.start + half, chord=crest, contour=contour, reply=True, rhythm=rhythm)
    # If a manual voice supports the lower runner, keep the runner below that held voice.
    # A moving pedal stays under the manual texture for the same reason.
    ceiling = min((chord_stack(slot, _OCTAVES[role])[_SUPPORT_TONES[role]]
                   for role in companions if roles[role] < roles[lead]), default=compass.sounding_high + 1)
    if crest[-1] >= ceiling:
        second = contour_run(onset=slot.start + half, chord=chord, contour=contour, reply=True, rhythm=rhythm)
    voices = {roles[lead]: first + second}
    voices.update({roles[role]: ((slot.start, slot.end - slot.start,
                                   chord_stack(slot, _OCTAVES[role])[_SUPPORT_TONES[role]]),)
                   for role in companions})
    return voices
