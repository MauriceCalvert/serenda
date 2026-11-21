"""Place a subject utterance and a separated chord in a harmonic slot."""

from fractions import Fraction

from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_opening import chord_stack
from composition_model.manual_pedal_theme import head_line
from planner.cell_transforms import invert_cell
from theory.grid_harmony import degree_of_pc


def recitative_bar(
    *, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell, scoring: Scoring,
    chord_length: Fraction, chord_first: bool,
) -> dict[int, Line]:
    """Speak from opposite edges of the slot, leaving room between events."""
    spoken = invert_cell(cell=cell) if chord_first else cell
    duration = sum(spoken.durations, Fraction(0))
    utterance_at = slot.end - duration if chord_first else slot.start
    chord_at = slot.start if chord_first else slot.end - chord_length
    assert duration + chord_length <= slot.end - slot.start, "recitative utterance and chord overlap"
    line = head_line(cell=spoken, key=slot.local_key, degree=degree_of_pc(pc=slot.root_pc, key=slot.local_key),
                     onset=utterance_at, octaves=(4, 3, 5), instrument=scoring.assignments[parts.lead],
                     fragment=False)
    if not chord_length:
        return {parts.lead: line}
    _, third, fifth = chord_stack(slot, 3)
    return {parts.lead: line + ((chord_at, chord_length, chord_stack(slot, 4)[0]),),
            parts.inner[0]: ((chord_at, chord_length, fifth),),
            parts.inner[-1]: ((chord_at, chord_length, third),),
            parts.foundation: ((chord_at, chord_length, chord_stack(slot, 2)[0]),)}
