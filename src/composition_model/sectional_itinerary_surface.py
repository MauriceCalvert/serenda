"""Realise each planned texture from a chord ladder, a gesture and a local seat."""

from dataclasses import replace
from fractions import Fraction
from itertools import groupby

from common.constants import PIECE_STEP_MAX_SEMITONES
from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.domain_model_parts import PITCH_CLASSES
from common.section_parts import SectionParts
from composition_model.sectional_itinerary_layout import Itinerary, Section
from composition_model.sectional_itinerary_gesture import gesture_options, ladder_for, phrase_height, realise_gesture
from composition_model.sectional_itinerary_support import support
from rng import RngSource
from theory.grid_harmony import slot_at

_DIMINISHED_SIZE = 4
_HAND_GAP = PIECE_STEP_MAX_SEMITONES + 1
_THIRD_AND_SEVENTH = (4, 10)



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


def _inner_lines(*, grips: list[tuple[Fraction, Fraction, int]], parts: SectionParts,
                 scoring: Scoring) -> dict[int, Line]:
    """Give the chordal support its own lines in the inner parts."""
    lines: dict[int, list[tuple[Fraction, Fraction, int]]] = {voice: [] for voice in parts.inner}
    for (onset, duration), group in groupby(grips, key=lambda note: note[:2]):
        pitches = sorted((pitch for _, _, pitch in group), reverse=True)
        for voice, pitch in zip(parts.inner, pitches):
            inst = scoring.assignments[voice]
            lo, hi = inst.sounding_low, inst.sounding_high
            candidates = range(lo + (pitch - lo) % PITCH_CLASSES, hi + 1, PITCH_CLASSES)
            assert candidates, f"Inner part {voice + 1} cannot play pitch class {pitch % PITCH_CLASSES}"
            midi = min(candidates, key=lambda candidate: abs(candidate - pitch))
            lines[voice].append((onset, duration, midi))
    return {voice: tuple(line) for voice, line in lines.items()}


def _support_parts(*, right: Line, left: Line, grips: list[tuple[Fraction, Fraction, int]],
                   parts: SectionParts, scoring: Scoring) -> tuple[dict[int, Line], Line]:
    lines = {parts.lead: right, parts.foundation: left}
    retained = grips
    if parts.inner:
        lines.update(_inner_lines(grips=grips, parts=parts, scoring=scoring))
        retained = [note for _, group in groupby(grips, key=lambda note: note[:2])
                    for note in sorted(group, key=lambda note: note[2], reverse=True)[len(parts.inner):]]
    return lines, tuple(retained)


def _section_surface(
    *, section: Section, spec: FigurationSpec, it: Itinerary, grid: HarmonicGrid, parts: SectionParts,
    scoring: Scoring, bar: Fraction, opening_shape: int, direction: bool, crest: int, incoming: int,
) -> FigurationSpec:
    low = scoring.assignments[parts.foundation]
    high = scoring.assignments[parts.lead]
    left: list[tuple[Fraction, Fraction, int]] = []
    grips: list[tuple[Fraction, Fraction, int]] = []
    right: list[tuple[Fraction, Fraction, int]] = []
    strikes: list[ChordalStrike] = []
    previous = incoming
    for rank in range(spec.bars):
        slot = slot_at(grid=grid, onset=(spec.start_bar + rank - 1) * bar)
        bass = _bass_grip(slot, low=low.planning_low(), high=low.sounding_high)
        height = phrase_height(spec.start_bar + rank, crest=crest, total=it.bars)
        target = high.sounding_low + int((high.sounding_high - high.sounding_low) * height)
        minimum = max(high.sounding_low, bass[-1] + _HAND_GAP)
        first_attack = len(right)
        if len(slot.chord_pcs) >= _DIMINISHED_SIZE:
            right.extend(_hinge_line(slot, minimum=minimum, maximum=high.sounding_high, target=previous))
        else:
            inversion = direction != (rank == spec.bars - 1)
            gesture, ladder = ladder_for(slot, minimum=minimum, maximum=high.sounding_high, target=target,
                                scalar=section.texture == "sweep", previous=previous, inversion=inversion,
                                choices=gesture_options(section.texture, rank=rank, bars=spec.bars, motif=opening_shape))
            right.extend(realise_gesture(slot=slot, gesture=gesture, ladder=ladder, inversion=inversion))
        previous = right[-1][2]
        bass_line, struck = support(slot, texture=section.texture, bass=bass, rank=rank, bars=spec.bars,
                                   treble=tuple(right[first_attack:]))
        left.extend(bass_line)
        grips.extend(struck)
        strikes.extend(ChordalStrike(onset, duration, pitch, opens_slot=onset == slot.start)
                       for onset, duration, pitch in bass_line)
    lines, retained = _support_parts(right=tuple(right), left=tuple(left), grips=grips, parts=parts, scoring=scoring)
    chordal = ChordalPlan(witness=f"{it.route}: {section.texture}", strikes=tuple(strikes),
                         lines=lines,
                         struck={parts.foundation: retained}, suspensions=(), cost=0, tried=0, fallbacks=())
    return replace(spec, chordal=chordal)


def realise_sections(
    *, it: Itinerary, specs: list[FigurationSpec], grid: HarmonicGrid, parts: SectionParts,
    scoring: Scoring, rng: RngSource, bar: Fraction,
) -> list[FigurationSpec]:
    direction = rng.choice((False, True))
    opening_shape = rng.randrange(len(specs))
    crest = it.journey()[-1][0] - 2
    lead = scoring.assignments[parts.lead]
    incoming = (lead.sounding_low + lead.sounding_high) // 2
    spans: list[FigurationSpec] = []
    for index, (section, spec) in enumerate(zip(it.sections, specs, strict=True)):
        span = _section_surface(section=section, spec=spec, it=it, grid=grid, parts=parts, scoring=scoring,
                                bar=bar, opening_shape=opening_shape, direction=direction != (index % 2 == 0),  # lawcheck: L028 -- alternate section directions
                                crest=crest, incoming=incoming)
        assert span.chordal is not None
        incoming = span.chordal.last(parts.lead)
        spans.append(span)
    return spans
