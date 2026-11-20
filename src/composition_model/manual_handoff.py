"""Plan body events from the state passed by the opening."""

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import ChordalPlan, Line
from common.section_parts import SectionParts
from composition_model.manual_handoff_rules import EntryOperation, OpeningArrival, PartRole
from composition_model.manual_imitation import running_imitation_bar
from composition_model.manual_pedal_opening import pedal_entrance, pedal_reply

MANUAL_HANDOFF_DELAY = Fraction(1, 2)


@dataclass(frozen=True)
class EntryContext:
    slot: HarmonicSlot
    cell: GestureCell
    degree: int
    parts: SectionParts
    scoring: Scoring


def _pedal_run(ctx: EntryContext) -> dict[int, Line]:
    pedal = ctx.parts.foundation
    return {pedal: pedal_entrance(cell=ctx.cell, slot=ctx.slot, instrument=ctx.scoring.assignments[pedal])}


def _manual_exchange(ctx: EntryContext) -> dict[int, Line]:
    return running_imitation_bar(slot=ctx.slot, cell=ctx.cell, degree=ctx.degree, index=0,
                                 delay=MANUAL_HANDOFF_DELAY, parts=ctx.parts, scoring=ctx.scoring)


def _chordal_reply(ctx: EntryContext) -> dict[int, Line]:
    return pedal_reply(onset=ctx.slot.start, slot=ctx.slot, parts=ctx.parts, cell=ctx.cell)


_OPERATIONS: dict[EntryOperation, Callable[[EntryContext], dict[int, Line]]] = {
    EntryOperation.PEDAL_RUN: _pedal_run,
    EntryOperation.OCTAVE_EXCHANGE: _manual_exchange,
    EntryOperation.CHORDAL_REPLY: _chordal_reply,
}


def handoff_bar(
    *, handoff: OpeningArrival, index: int, slot: HarmonicSlot, cell: GestureCell, degree: int,
    parts: SectionParts, scoring: Scoring,
) -> dict[int, Line] | None:
    if index >= len(handoff.body):
        return None
    entry = handoff.body[index]
    roles = dict(zip(PartRole, (parts.lead, *parts.inner, parts.foundation), strict=True))
    voices = _OPERATIONS[entry.operation](EntryContext(slot, cell, degree, parts, scoring))
    lead = roles[entry.lead]
    assert set(voices) == {lead, *(roles[role] for role in entry.companions)}, (
        f"{handoff.name}: {entry.operation.value} produced parts {sorted(voices)} outside the entry contract")
    assert voices[lead][0][0] == slot.start, (
        f"{handoff.name}: {entry.lead.value} must lead at the opening of the body event")
    return voices


def validate_opening_release(*, opening: ChordalPlan, boundary: Fraction) -> None:
    """Each body entry starts with the parts declared by its operation."""
    assert all(onset + duration <= boundary for line in opening.lines.values() for onset, duration, _ in line), (
        f"the organ opening must release every voice by the body entrance at {boundary}")
