"""Spaced subject fragments that answer across the manuals."""

from fractions import Fraction

from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_theme import head_line
from theory.grid_harmony import degree_of_pc

_ANSWER_AT = Fraction(1, 2)
_HIGH, _LOW = (4, 5, 3), (3, 2, 4)
_MIN_ATTACKS = 2
FRAGMENT_ATTACKS = (_MIN_ATTACKS, 3, 4)


def fragment_bar(
    *, slot: HarmonicSlot, cell: GestureCell, target: int, parts: SectionParts, scoring: Scoring,
) -> dict[int, Line]:
    """Answer a head with a truncated version over the same harmony."""
    upper, lower = parts.lead, parts.inner[-1]
    lead, reply = (upper, lower) if target >= 0 else (lower, upper)
    lead_seat, reply_seat = (_HIGH, _LOW) if target >= 0 else (_LOW, _HIGH)
    degree = degree_of_pc(pc=slot.root_pc, key=slot.local_key)
    count = min(len(cell.durations), max(_MIN_ATTACKS, abs(target)))
    fragment = GestureCell(intervals=cell.intervals[:count - 1], durations=cell.durations[:count])
    return {
        lead: head_line(cell=cell, key=slot.local_key, degree=degree, onset=slot.start,
                        octaves=lead_seat, instrument=scoring.assignments[lead], fragment=False),
        reply: head_line(cell=fragment, key=slot.local_key, degree=degree, onset=slot.start + _ANSWER_AT,
                         octaves=reply_seat, instrument=scoring.assignments[reply], fragment=False),
    }
