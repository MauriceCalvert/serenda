"""Realise each planned texture from a chord ladder, a gesture and a local seat."""

from dataclasses import replace
from fractions import Fraction

from common.constants import PIECE_STEP_MAX_SEMITONES
from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.domain_model_parts import PITCH_CLASSES
from common.section_parts import SectionParts
from composition_model.sectional_itinerary_layout import Itinerary, Section
from composition_model.sectional_itinerary_gesture import gesture_for, ladder_for, phrase_height, realise_gesture
from rng import RngSource
from theory.grid_harmony import slot_at

_DIMINISHED_SIZE = 4
_HAND_GAP = PIECE_STEP_MAX_SEMITONES + 1
_THIRD_AND_SEVENTH = (4, 10)
_QUARTER = Fraction(1, 4)
_HALF = Fraction(1, 2)



def _bass_grip(slot: HarmonicSlot, *, low: int, high: int) -> tuple[int, ...]:
    offsets = tuple(sorted((pc - slot.root_pc) % PITCH_CLASSES for pc in slot.chord_pcs if pc != slot.root_pc))
    tones = _THIRD_AND_SEVENTH if len(slot.chord_pcs) > _DIMINISHED_SIZE else offsets[:2]
    reach = max(tones)
    seats = [p for p in range(low, high - reach + 1) if p % PITCH_CLASSES == slot.root_pc]  # lawcheck: L028 -- pitch-class seat
    assert seats, f"root of {slot.numeral} in {slot.local_key} has no playable grip"
    root = seats[0]
    return (root, *(root + interval for interval in tones))



def _hinge_line(slot: HarmonicSlot, *, minimum: int, maximum: int, target: int) -> Line:
    """State the same diminished collection in both readings of the pivot."""
    pcs = slot.chord_pcs if len(slot.chord_pcs) == _DIMINISHED_SIZE else slot.chord_pcs - {slot.root_pc}
    pitches = sorted(min((p for p in range(minimum, maximum + 1) if p % PITCH_CLASSES == pc),
                         key=lambda p: abs(p - target)) for pc in pcs)  # lawcheck: L028 -- pitch-class seat
    first = min(range(len(pitches)), key=lambda i: abs(pitches[i] - target))
    pitches = pitches[first:] + pitches[:first]
    beat = (slot.end - slot.start) / len(pitches)
    return tuple((slot.start + index * beat, beat, pitch) for index, pitch in enumerate(pitches))


def _support(*, slot: HarmonicSlot, texture: str, bass: tuple[int, ...], rank: int) -> tuple[Line, Line]:
    if texture == "recitative" or texture == "reply":
        length = _HALF if rank % 2 == 0 else _QUARTER  # lawcheck: L028 -- alternate accents
        return ((slot.start, length, bass[0]),), tuple((slot.start, length, p) for p in bass[1:])
    line = ((slot.start, _HALF, bass[0]), (slot.start + _HALF, _HALF, bass[-1]))
    grip = tuple((slot.start, _HALF, p) for p in bass[1:]) if rank % 3 != 1 else ()  # lawcheck: L028 -- thin the run at its middle
    return line, grip


def _section_surface(
    *, section: Section, spec: FigurationSpec, it: Itinerary, grid: HarmonicGrid, parts: SectionParts,
    scoring: Scoring, opening_shape: int, direction: bool, crest: int, incoming: int,
) -> FigurationSpec:
    low = scoring.assignments[parts.foundation]
    high = scoring.assignments[parts.lead]
    left: list[tuple[Fraction, Fraction, int]] = []
    grips: list[tuple[Fraction, Fraction, int]] = []
    right: list[tuple[Fraction, Fraction, int]] = []
    strikes: list[ChordalStrike] = []
    previous = incoming
    for rank in range(spec.bars):
        slot = slot_at(grid=grid, onset=Fraction(spec.start_bar + rank - 1))
        bass = _bass_grip(slot, low=low.planning_low(), high=low.sounding_high)
        gesture = gesture_for(section.texture, rank=rank, bars=spec.bars, motif=opening_shape)
        height = phrase_height(spec.start_bar + rank, crest=crest, total=it.bars)
        target = high.sounding_low + int((high.sounding_high - high.sounding_low) * height)
        minimum = max(high.sounding_low, bass[-1] + _HAND_GAP)
        if len(slot.chord_pcs) >= _DIMINISHED_SIZE:
            right.extend(_hinge_line(slot, minimum=minimum, maximum=high.sounding_high, target=previous))
        else:
            inversion = direction != (rank == spec.bars - 1)
            attack = ~gesture.contour[0] if inversion else gesture.contour[0]
            ladder = ladder_for(slot, minimum=minimum, maximum=high.sounding_high, target=target,
                                scalar=section.texture == "sweep", previous=previous, attack=attack)
            right.extend(realise_gesture(slot=slot, gesture=gesture, ladder=ladder, inversion=inversion))
        previous = right[-1][2]
        bass_line, struck = _support(slot=slot, texture=section.texture, bass=bass, rank=rank)
        left.extend(bass_line)
        grips.extend(struck)
        strikes.append(ChordalStrike(slot.start, slot.end - slot.start, bass[0], opens_slot=True))
    chordal = ChordalPlan(witness=f"{it.route}: {section.texture}", strikes=tuple(strikes),
                         lines={parts.lead: tuple(right), parts.foundation: tuple(left)},
                         struck={parts.foundation: tuple(grips)}, suspensions=(), cost=0, tried=0, fallbacks=())
    return replace(spec, chordal=chordal)


def realise_sections(
    *, it: Itinerary, specs: list[FigurationSpec], grid: HarmonicGrid, parts: SectionParts,
    scoring: Scoring, rng: RngSource,
) -> list[FigurationSpec]:
    direction = rng.choice((False, True))
    opening_shape = rng.randrange(len(specs))
    crest = it.journey()[-1][0] - 2
    lead = scoring.assignments[parts.lead]
    incoming = (lead.sounding_low + lead.sounding_high) // 2
    spans: list[FigurationSpec] = []
    for index, (section, spec) in enumerate(zip(it.sections, specs, strict=True)):
        span = _section_surface(section=section, spec=spec, it=it, grid=grid, parts=parts, scoring=scoring,
                                opening_shape=opening_shape, direction=direction != (index % 2 == 0),  # lawcheck: L028 -- alternate section directions
                                crest=crest, incoming=incoming)
        assert span.chordal is not None
        incoming = span.chordal.last(parts.lead)
        spans.append(span)
    return spans
