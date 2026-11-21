"""Plan body events from the state passed by the opening."""

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import ChordalPlan, Line
from common.section_parts import SectionParts
from composition_model.manual_handoff_rules import EntryOperation, OpeningArrival, PartRole
from composition_model.manual_suspension import BEAT, resolve_upper
from composition_model.manual_imitation import manual_echo_bar, manual_sequence_link, parallel_flourish, running_imitation_bar
from composition_model.manual_contrary import expand_manuals
from composition_model.manual_chord_flourish import antiphonal_chords
from composition_model.manual_ostinato import ostinato_bar
from composition_model.manual_pedal_opening import pedal_entrance, pedal_reply

MANUAL_HANDOFF_DELAY = Fraction(1, 2)


@dataclass(frozen=True)
class EntryContext:
    slot: HarmonicSlot
    cell: GestureCell
    degree: int
    parts: SectionParts
    scoring: Scoring
    following: HarmonicSlot | None


def _pedal_run(ctx: EntryContext) -> dict[int, Line]:
    pedal = ctx.parts.foundation
    return {pedal: pedal_entrance(cell=ctx.cell, slot=ctx.slot, instrument=ctx.scoring.assignments[pedal])}


def _manual_exchange(ctx: EntryContext) -> dict[int, Line]:
    return running_imitation_bar(slot=ctx.slot, cell=ctx.cell, degree=ctx.degree, index=0,
                                 delay=MANUAL_HANDOFF_DELAY, parts=ctx.parts, scoring=ctx.scoring)


def _chordal_reply(ctx: EntryContext) -> dict[int, Line]:
    return pedal_reply(onset=ctx.slot.start, slot=ctx.slot, parts=ctx.parts, cell=ctx.cell)


def _compressed_reply(ctx: EntryContext) -> dict[int, Line]:
    following = ctx.following
    assert following is not None, "a compressed reply requires two planned harmonic slots"
    first = _chordal_reply(ctx)
    second = pedal_reply(onset=following.start, slot=following, parts=ctx.parts, cell=ctx.cell)
    return {part: line + second[part] for part, line in first.items()}


def _third_led_reply(ctx: EntryContext) -> dict[int, Line]:
    return pedal_reply(onset=ctx.slot.start, slot=ctx.slot, parts=ctx.parts, cell=ctx.cell, third_led=True)


def _resolve_suspension(ctx: EntryContext) -> dict[int, Line]:
    return resolve_upper(slot=ctx.slot, parts=ctx.parts)


def _pedal_ostinato(ctx: EntryContext) -> dict[int, Line]:
    return ostinato_bar(slot=ctx.slot, cell=ctx.cell, parts=ctx.parts, scoring=ctx.scoring)


def _contrary_expansion(ctx: EntryContext) -> dict[int, Line]:
    return expand_manuals(slot=ctx.slot, cell=ctx.cell, parts=ctx.parts, scoring=ctx.scoring)


def _manual_echo(ctx: EntryContext) -> dict[int, Line]:
    return manual_echo_bar(slot=ctx.slot, cell=ctx.cell, parts=ctx.parts, scoring=ctx.scoring)


def _manual_sequence(ctx: EntryContext) -> dict[int, Line]:
    upper = ctx.parts.lead
    return {upper: manual_sequence_link(slot=ctx.slot, cell=ctx.cell, instrument=ctx.scoring.assignments[upper])}


def _antiphonal(ctx: EntryContext) -> dict[int, Line]:
    return antiphonal_chords(slot=ctx.slot, parts=ctx.parts, cell=ctx.cell)


def _parallel_flourish(ctx: EntryContext) -> dict[int, Line]:
    return parallel_flourish(slot=ctx.slot, cell=ctx.cell, parts=ctx.parts, scoring=ctx.scoring)


_OPERATIONS: dict[EntryOperation, Callable[[EntryContext], dict[int, Line]]] = {
    EntryOperation.PEDAL_RUN: _pedal_run,
    EntryOperation.PEDAL_OSTINATO: _pedal_ostinato,
    EntryOperation.CONTRARY_EXPANSION: _contrary_expansion,
    EntryOperation.MANUAL_ECHO: _manual_echo,
    EntryOperation.ANTIPHONAL_CHORDS: _antiphonal,
    EntryOperation.PARALLEL_FLOURISH: _parallel_flourish,
    EntryOperation.MANUAL_SEQUENCE: _manual_sequence,
    EntryOperation.OCTAVE_EXCHANGE: _manual_exchange,
    EntryOperation.CHORDAL_REPLY: _chordal_reply,
    EntryOperation.COMPRESSED_REPLY: _compressed_reply,
    EntryOperation.THIRD_LED_REPLY: _third_led_reply,
    EntryOperation.RESOLVE_SUSPENSION: _resolve_suspension,
}


def handoff_bar(
    *, handoff: OpeningArrival, index: int, slot: HarmonicSlot, cell: GestureCell, degree: int,
    parts: SectionParts, scoring: Scoring, following: HarmonicSlot | None = None,
) -> dict[int, Line] | None:
    if index >= len(handoff.body):
        return None
    entry = handoff.body[index]
    roles = dict(zip(PartRole, (parts.lead, *parts.inner, parts.foundation), strict=True))
    voices = _OPERATIONS[entry.operation](EntryContext(slot, cell, degree, parts, scoring, following))
    lead = roles[entry.lead]
    assert set(voices) == {lead, *(roles[role] for role in entry.companions)}, (
        f"{handoff.name}: {entry.operation.value} produced parts {sorted(voices)} outside the entry contract")
    assert voices[lead][0][0] == slot.start, (
        f"{handoff.name}: {entry.lead.value} must lead at the opening of the body event")
    return voices


def validate_opening_release(*, opening: ChordalPlan, boundary: Fraction, carry_part: int | None = None) -> None:
    """Only a declared prepared note may sound across the opening boundary."""
    carried = {part for part, line in opening.lines.items() for onset, duration, _ in line
               if onset + duration > boundary}
    if carry_part is not None:
        assert carried == {carry_part}, (
            f"only the prepared voice may carry into the body at {boundary}")
        onset, duration, _ = opening.lines[carry_part][-1]
        assert onset == boundary - BEAT and onset + duration == boundary + BEAT, (
            f"the prepared voice must tie across the boundary at {boundary}")
        return
    assert not carried, (
        f"the organ opening must release every voice by the body entrance at {boundary}")
