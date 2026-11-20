"""Opening arrival and the body texture that follows it."""

from enum import Enum

from common.constants_taxonomy import CHORD_FLOURISH_IDIOM, PEDAL_ENTRANCE_IDIOM
from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_imitation import running_imitation_bar
from composition_model.manual_pedal_opening import pedal_entrance, pedal_reply
from fractions import Fraction
from rng import RngSource


MANUAL_HANDOFF_DELAY = Fraction(1, 2)


class ManualHandoff(Enum):
    CALL = "brief pedal answer"
    PEDAL = "pedal takeover and chordal reply"
    MANUALS = "dominant prolongation in manual imitation, then pedal on tonic"


def draw_handoff(*, idiom: str | None, rng: RngSource) -> ManualHandoff:
    if idiom == PEDAL_ENTRANCE_IDIOM:
        return ManualHandoff.PEDAL
    if idiom == CHORD_FLOURISH_IDIOM:
        return rng.choice((ManualHandoff.PEDAL, ManualHandoff.MANUALS))
    return ManualHandoff.CALL


def handoff_bar(
    *, handoff: ManualHandoff, index: int, slot: HarmonicSlot, cell: GestureCell, degree: int,
    parts: SectionParts, scoring: Scoring,
) -> dict[int, Line] | None:
    if handoff is ManualHandoff.CALL or index > 1:
        return None
    if index == 1:
        return pedal_reply(onset=slot.start, slot=slot, parts=parts, cell=cell)
    if handoff is ManualHandoff.MANUALS:
        return running_imitation_bar(slot=slot, cell=cell, degree=degree, index=index, delay=MANUAL_HANDOFF_DELAY,
                                     parts=parts, scoring=scoring)
    return {parts.foundation: pedal_entrance(
        cell=cell, slot=slot, instrument=scoring.assignments[parts.foundation])}
