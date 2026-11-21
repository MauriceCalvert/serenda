"""Prepare and resolve a held upper note at the organ opening's boundary."""

from dataclasses import replace
from fractions import Fraction

from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import FigurationSpec, GestureCell, HarmonicSlot
from common.domain_chordal import ChordalPlan, Line, Suspension
from common.section_parts import SectionParts
from composition_model.manual_pedal_opening import chord_stack
from composition_model.manual_pedal_theme import chordal_contour, contour_run

BEAT = Fraction(1, 4)
_FOURTH = 5
_DOWN_STEP = (1, 2)


def prepare_upper(*, voices: dict[int, Line], slot: HarmonicSlot, parts: SectionParts) -> dict[int, Line]:
    """Prepare the fourth of the incoming dominant in the opening's final chord."""
    upper = voices[parts.lead]
    onset, length, _ = upper[-1]
    assert onset + length == slot.end and length >= BEAT, "the last opening chord must prepare a full beat"
    held = chord_stack(slot, 4)[2]
    preparation = ((onset, length - BEAT, held),) if length > BEAT else ()
    voices[parts.lead] = upper[:-1] + preparation + ((slot.end - BEAT, BEAT + BEAT, held),)
    alto, tenor = parts.inner
    root, third, _ = chord_stack(slot, 3)
    voices[alto], voices[tenor] = ((onset, length, third),), ((onset, length, root),)
    return voices


def suspension_at(*, slot: HarmonicSlot, part: int) -> Suspension:
    root, third, _ = chord_stack(slot, 4)
    held = root + _FOURTH
    assert held % PIECE_OCTAVE_SEMITONES not in slot.chord_pcs and held - third in _DOWN_STEP, (
        f"{slot.local_key} {slot.numeral}: expected a dissonant fourth resolving by a step")
    return Suspension(onset=slot.start, part=part, held=held, resolution=third)


def resolve_upper(*, slot: HarmonicSlot, parts: SectionParts) -> dict[int, Line]:
    """The feet and inner voices strike while the top holds, then the top resolves."""
    onset = slot.start
    length = slot.end - onset
    root, _, fifth = chord_stack(slot, 3)
    suspension = suspension_at(slot=slot, part=parts.lead)
    alto, tenor = parts.inner
    return {
        parts.lead: ((onset + BEAT, length - BEAT, suspension.resolution),),
        alto: ((onset, length, fifth),),
        tenor: ((onset, length, root),),
        parts.foundation: ((onset, length, chord_stack(slot, 2)[0]),),
    }


def dissonant_attack(*, slot: HarmonicSlot, parts: SectionParts) -> dict[int, Line]:
    """Strike the fourth and resolve down to the third over the held chord."""
    voices = resolve_upper(slot=slot, parts=parts)
    appoggiatura = suspension_at(slot=slot, part=parts.lead)
    voices[parts.lead] = ((slot.start, BEAT, appoggiatura.held),) + voices[parts.lead]
    return voices


def dissonant_answer(*, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell) -> dict[int, Line]:
    """Develop the resolution into a subject-shaped reply within the chord."""
    voices = dissonant_attack(slot=slot, parts=parts)
    attack, (onset, length, third) = voices[parts.lead]
    departure = onset + BEAT
    assert departure + sum(cell.durations) <= onset + length, "the answer must fit the resolved chord"
    run = contour_run(onset=departure, chord=chord_stack(slot, 4), contour=chordal_contour(cell),
                      reply=False, rhythm=cell.durations)
    voices[parts.lead] = (attack, (onset, departure - onset, third)) + run
    return voices


def join_carried_spans(spans: list[FigurationSpec]) -> list[FigurationSpec]:
    """A tied note and its resolution share one score owner."""
    opening, entry, *rest = spans
    before, after = opening.chordal, entry.chordal
    assert before is not None and after is not None and len(after.suspensions) == 1
    suspension = after.suspensions[0]
    attack, duration, pitch = before.lines[suspension.part][-1]
    resolution = after.lines[suspension.part][0]
    assert (pitch, attack + duration) == (suspension.held, resolution[0]), (
        "the note prepared in the opening must be the one released at the resolution")
    lines = {part: before.lines.get(part, ()) + after.lines.get(part, ())
             for part in before.lines.keys() | after.lines.keys()}
    plan = ChordalPlan(witness="manual opening with prepared suspension", strikes=before.strikes + after.strikes,
                       lines=lines, suspensions=after.suspensions, cost=0, tried=0, fallbacks=())
    span = replace(opening, bars=opening.bars + entry.bars,
                   progression=opening.progression + entry.progression, chordal=plan)
    return [span, *rest]
