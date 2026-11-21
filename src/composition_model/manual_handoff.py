"""Plan body events from the state passed by the opening."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import GestureCell, HarmonicSlot, Scoring
from common.domain_chordal import Line
from common.section_parts import SectionParts
from composition_model.manual_handoff_rules import BodyEntry, EntryOperation, PartRole
from composition_model.manual_body_motion import body_run
from planner.cell_transforms import invert_cell
from composition_model.manual_suspension import resolve_upper
from composition_model.manual_imitation import manual_echo_bar, manual_sequence_link, parallel_flourish, running_imitation_bar
from composition_model.manual_contrary import expand_manuals
from composition_model.manual_chord_flourish import antiphonal_chords, rhetorical_chord
from composition_model.manual_ostinato import ostinato_bar
from composition_model.manual_pedal_opening import chord_stack, pedal_entrance, pedal_reply
from composition_model.manual_pedal_theme import chordal_contour, contour_run

MANUAL_HANDOFF_DELAY = Fraction(1, 2)


@dataclass(frozen=True)
class EntryContext:
    slot: HarmonicSlot
    cell: GestureCell
    degree: int
    parts: SectionParts
    scoring: Scoring
    following: HarmonicSlot | None
    lead: PartRole
    companions: tuple[PartRole, ...]


def _sustained_reply(ctx: EntryContext) -> dict[int, Line]:
    return rhetorical_chord(slot=ctx.slot, parts=ctx.parts, layout=(ctx.slot.end - ctx.slot.start,))


def _body_run(ctx: EntryContext) -> dict[int, Line]:
    return body_run(slot=ctx.slot, cell=ctx.cell, lead=ctx.lead, companions=ctx.companions,
                    parts=ctx.parts, scoring=ctx.scoring)


def _body_inversion(ctx: EntryContext) -> dict[int, Line]:
    return _body_run(replace(ctx, cell=invert_cell(cell=ctx.cell)))


def _body_relay(ctx: EntryContext) -> dict[int, Line]:
    return running_imitation_bar(slot=ctx.slot, cell=ctx.cell, degree=1,
                                 index=int(ctx.lead is PartRole.LOWER), delay=MANUAL_HANDOFF_DELAY,
                                 parts=ctx.parts, scoring=ctx.scoring)


def _pedal_run(ctx: EntryContext) -> dict[int, Line]:
    pedal = ctx.parts.foundation
    return {pedal: pedal_entrance(cell=ctx.cell, slot=ctx.slot, instrument=ctx.scoring.assignments[pedal])}


def _pedal_sequence(ctx: EntryContext) -> dict[int, Line]:
    pedal = ctx.parts.foundation
    return {pedal: pedal_entrance(cell=ctx.cell, slot=ctx.slot, instrument=ctx.scoring.assignments[pedal],
                                 transpose=True)}


def _inverted_ostinato(ctx: EntryContext) -> dict[int, Line]:
    return _pedal_ostinato(replace(ctx, cell=invert_cell(cell=ctx.cell)))


def _lower_supported_reply(ctx: EntryContext) -> dict[int, Line]:
    start = ctx.slot.start
    chord = chord_stack(ctx.slot, 4)
    answer = contour_run(onset=start, chord=chord, contour=chordal_contour(ctx.cell),
                         reply=True, rhythm=ctx.cell.durations + ctx.cell.durations)
    arrival = answer[-1][0] + answer[-1][1]
    if arrival < ctx.slot.end:
        answer += ((arrival, ctx.slot.end - arrival, chord[1]),)
    return {ctx.parts.lead: answer,
            ctx.parts.inner[-1]: ((start, ctx.slot.end - start, chord_stack(ctx.slot, 3)[0]),)}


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
    assert ctx.lead in (PartRole.UPPER, PartRole.LOWER), "a manual sequence needs a manual leader"
    lower = ctx.lead is PartRole.LOWER
    part = ctx.parts.inner[-1] if lower else ctx.parts.lead
    return {part: manual_sequence_link(slot=ctx.slot, cell=ctx.cell,
                                       instrument=ctx.scoring.assignments[part], lower=lower)}


def _inverted_sequence(ctx: EntryContext) -> dict[int, Line]:
    return _manual_sequence(replace(ctx, cell=invert_cell(cell=ctx.cell)))


def _antiphonal(ctx: EntryContext) -> dict[int, Line]:
    return antiphonal_chords(slot=ctx.slot, parts=ctx.parts, cell=ctx.cell)


def _parallel_flourish(ctx: EntryContext) -> dict[int, Line]:
    return parallel_flourish(slot=ctx.slot, cell=ctx.cell, parts=ctx.parts, scoring=ctx.scoring)


_OPERATIONS: dict[EntryOperation, Callable[[EntryContext], dict[int, Line]]] = {
    EntryOperation.PEDAL_RUN: _pedal_run,
    EntryOperation.BODY_RUN: _body_run,
    EntryOperation.SUSTAINED_REPLY: _sustained_reply,
    EntryOperation.BODY_INVERSION: _body_inversion,
    EntryOperation.BODY_RELAY: _body_relay,
    EntryOperation.PEDAL_SEQUENCE: _pedal_sequence,
    EntryOperation.INVERTED_OSTINATO: _inverted_ostinato,
    EntryOperation.LOWER_SUPPORTED_REPLY: _lower_supported_reply,
    EntryOperation.PEDAL_OSTINATO: _pedal_ostinato,
    EntryOperation.CONTRARY_EXPANSION: _contrary_expansion,
    EntryOperation.MANUAL_ECHO: _manual_echo,
    EntryOperation.ANTIPHONAL_CHORDS: _antiphonal,
    EntryOperation.PARALLEL_FLOURISH: _parallel_flourish,
    EntryOperation.MANUAL_SEQUENCE: _manual_sequence,
    EntryOperation.INVERTED_SEQUENCE: _inverted_sequence,
    EntryOperation.OCTAVE_EXCHANGE: _manual_exchange,
    EntryOperation.CHORDAL_REPLY: _chordal_reply,
    EntryOperation.COMPRESSED_REPLY: _compressed_reply,
    EntryOperation.THIRD_LED_REPLY: _third_led_reply,
    EntryOperation.RESOLVE_SUSPENSION: _resolve_suspension,
}


def handoff_bar(
    *, name: str, entries: tuple[BodyEntry, ...], index: int, slot: HarmonicSlot, cell: GestureCell, degree: int,
    parts: SectionParts, scoring: Scoring, following: HarmonicSlot | None = None,
) -> dict[int, Line] | None:
    if index >= len(entries):
        return None
    entry = entries[index]
    roles = dict(zip(PartRole, (parts.lead, *parts.inner, parts.foundation), strict=True))
    voices = _OPERATIONS[entry.operation](EntryContext(slot, cell, degree, parts, scoring, following, entry.lead, entry.companions))
    lead = roles[entry.lead]
    assert set(voices) == {lead, *(roles[role] for role in entry.companions)}, (
        f"{name}: {entry.operation.value} produced parts {sorted(voices)} outside the entry contract")
    assert voices[lead][0][0] == slot.start, (
        f"{name}: {entry.lead.value} must lead at the opening of the body event")
    return voices
