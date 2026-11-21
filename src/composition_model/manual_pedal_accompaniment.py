"""Realize the organ's accompanied running and chordal reply bars."""

from fractions import Fraction

from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_form import RunProfile
from composition_model.manual_pedal_opening import chord_stack
from composition_model.manual_pedal_theme import chordal_contour, contour_run, head_line


_HALF = Fraction(1, 2)
_ROOT, _THIRD, _FIFTH = range(3)


def accompanied_bar(
    *, onset: Fraction, index: int, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell,
    scoring: Scoring, chordal: bool, run_profile: RunProfile,
) -> dict[int, Line]:
    alto, tenor = parts.inner
    bass = chord_stack(slot, 2)[_ROOT]
    middle = chord_stack(slot, 3)
    upper = chord_stack(slot, 4)
    offset, rhythm, fifth_above = run_profile
    exposed = not chordal and index == 0
    bass_onset = onset + _HALF if exposed else onset
    lead, lower = (), ()
    bass_end = onset + (_HALF if chordal and index == 0 else 1)
    pedal = ((bass_onset, bass_end - bass_onset, bass),)
    if exposed:
        pedal = head_line(cell=cell, key=slot.local_key, degree=1, onset=onset, octaves=(2, 3, 1),
                          instrument=scoring.assignments[parts.foundation], fragment=True) + pedal
    if chordal and index == 0:
        lower = head_line(cell=cell, key=slot.local_key, degree=1, onset=onset + _HALF, octaves=(3, 4, 2),
                          instrument=scoring.assignments[tenor], fragment=True)
    else:
        lead = contour_run(onset=onset + offset, chord=upper, contour=chordal_contour(cell),
                    reply=chordal, rhythm=rhythm)
    reply_first = chordal and offset > 0
    run_span = offset + sum(rhythm, Fraction(0))
    held = offset if reply_first else 1 - run_span
    reply_at = onset if reply_first else onset + run_span
    if held > 0:
        top = (_FIFTH if fifth_above else _ROOT) if chordal else _THIRD
        lead += ((reply_at, held, upper[top]),)
    voices = {parts.lead: lead, parts.foundation: pedal}
    if chordal:
        high, low = (_THIRD, _ROOT) if fifth_above else (_FIFTH, _THIRD)
        voices.update({alto: ((reply_at, held, middle[high]),), tenor: ((reply_at, held, middle[low]),) + lower})
    return voices
