"""Realise each planned texture from a chord ladder, a gesture and a local seat."""

from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants import PIECE_STEP_MAX_SEMITONES
from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.domain_model_parts import PITCH_CLASSES
from common.section_parts import SectionParts
from composition_model.sectional_itinerary_layout import Itinerary, Section
from rng import RngSource
from theory.grid_harmony import natural_scale_pcs, slot_at

_DIMINISHED_SIZE = 4
_HAND_GAP = PIECE_STEP_MAX_SEMITONES + 1
_LADDER_SIZE = 7
_THIRD_AND_SEVENTH = (4, 10)
_QUARTER = Fraction(1, 4)
_HALF = Fraction(1, 2)


@dataclass(frozen=True)
class Gesture:
    weights: tuple[int, ...]  # negative means a rest
    contour: tuple[int, ...]


# Authored rhythms representing declamation, free runs, broken chords, and answered calls.
_GESTURES = {
    "sweep": (
        Gesture((-4, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1), (0, 2, 1, 3, 4, 2, 3, 5, 4, 3, 2, 1)),
        Gesture((2, 1, 1, 1, 1, 1, 1, 2, 1, 1, 2, 2), (4, 5, 6, 4, 3, 4, 2, 3, 1, 2, 0, 1)),
    ),
    "recitative": (
        Gesture((3, 1, 2, -2), (3, 2, 3)),
        Gesture((-1, 2, 1, 1, 3), (1, 3, 2, 1)),
        Gesture((2, 1, 1, -1, 1, 2), (4, 3, 2, 1, 2)),
    ),
    "cascade": (
        Gesture((1,) * 8, (0, 2, 4, 5, 2, 3, 1, 2)),
        Gesture((1,) * 16, (5, 3, 4, 2, 3, 1, 2, 0, 2, 3, 5, 6, 5, 3, 2, 1)),
        Gesture((2, 1, 1, 2, 2), (4, 2, 3, 5, 2)),
    ),
    "reply": (
        Gesture((-2, 1, 1, 2, 2), (2, 4, 3, 2)),
        Gesture((2, 2, -1, 1, 1, 1), (1, 3, 2, 4, 2)),
    ),
}


def _bass_grip(slot: HarmonicSlot, *, low: int, high: int) -> tuple[int, ...]:
    offsets = tuple(sorted((pc - slot.root_pc) % PITCH_CLASSES for pc in slot.chord_pcs if pc != slot.root_pc))
    tones = _THIRD_AND_SEVENTH if len(slot.chord_pcs) > _DIMINISHED_SIZE else offsets[:2]
    reach = max(tones)
    seats = [p for p in range(low, high - reach + 1) if p % PITCH_CLASSES == slot.root_pc]  # lawcheck: L028 -- pitch-class seat
    assert seats, f"root of {slot.numeral} in {slot.local_key} has no playable grip"
    root = min(seats, key=lambda pitch: abs(pitch - (low * 2 + high) / 3))
    return (root, *(root + interval for interval in tones))


def _ladder(slot: HarmonicSlot, *, minimum: int, maximum: int, target: int, scalar: bool) -> tuple[int, ...]:
    scale = set(natural_scale_pcs(key=slot.local_key)) - slot.raised_natural_pcs
    pcs = slot.chord_pcs | scale if scalar else slot.chord_pcs
    candidates = [p for p in range(minimum, maximum + 1) if p % PITCH_CLASSES in pcs]  # lawcheck: L028 -- chord-tone lattice
    assert len(candidates) >= _LADDER_SIZE, (
        f"{slot.local_key} {slot.numeral}: no seven-tone ladder in {minimum}..{maximum}")
    ladders = [tuple(candidates[i:i + _LADDER_SIZE]) for i in range(len(candidates) - _LADDER_SIZE + 1)]
    return min(ladders, key=lambda line: abs(line[len(line) // 2] - target))


def _line(*, slot: HarmonicSlot, gesture: Gesture, ladder: tuple[int, ...], inversion: bool) -> Line:
    seat = ladder[::-1] if inversion else ladder
    length = slot.end - slot.start
    unit = length / sum(map(abs, gesture.weights))
    clock = slot.start
    contour = iter(gesture.contour)
    line: list[tuple[Fraction, Fraction, int]] = []
    for weight in gesture.weights:
        span = abs(weight) * unit
        if weight > 0:
            line.append((clock, span, seat[next(contour)]))
        clock += span
    return tuple(line)


def _hinge_line(slot: HarmonicSlot, *, minimum: int, maximum: int, target: int) -> Line:
    """State the same diminished collection in both readings of the pivot."""
    pcs = slot.chord_pcs if len(slot.chord_pcs) == _DIMINISHED_SIZE else slot.chord_pcs - {slot.root_pc}
    pitches = sorted(min((p for p in range(minimum, maximum + 1) if p % PITCH_CLASSES == pc),
                         key=lambda p: abs(p - target)) for pc in pcs)  # lawcheck: L028 -- pitch-class seat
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
    scoring: Scoring, rng: RngSource, opening_shape: int, direction: bool,
) -> FigurationSpec:
    low = scoring.assignments[parts.foundation]
    high = scoring.assignments[parts.lead]
    left: list[tuple[Fraction, Fraction, int]] = []
    grips: list[tuple[Fraction, Fraction, int]] = []
    right: list[tuple[Fraction, Fraction, int]] = []
    strikes: list[ChordalStrike] = []
    gestures = _GESTURES[section.texture]
    for rank in range(spec.bars):
        slot = slot_at(grid=grid, onset=Fraction(spec.start_bar + rank - 1))
        bass = _bass_grip(slot, low=low.sounding_low, high=low.sounding_high)
        gesture = gestures[(opening_shape + rank // 2 + rng.randrange(len(gestures))) % len(gestures)]  # lawcheck: L028 -- gesture index
        # Aim lower near openings and in recitatives, then broaden the register in the later running spans.
        height = Fraction(spec.start_bar + rank, it.bars)
        target = high.sounding_low + int((high.sounding_high - high.sounding_low) * height)
        minimum = max(high.sounding_low, bass[-1] + _HAND_GAP)
        if len(slot.chord_pcs) >= _DIMINISHED_SIZE:
            right.extend(_hinge_line(slot, minimum=minimum, maximum=high.sounding_high, target=target))
        else:
            ladder = _ladder(slot, minimum=minimum, maximum=high.sounding_high, target=target,
                             scalar=section.texture == "sweep")
            right.extend(_line(slot=slot, gesture=gesture, ladder=ladder,
                               inversion=direction != (rank % 4 == 3)))  # lawcheck: L028 -- reverse the closing bar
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
    opening_shape = rng.randrange(min(map(len, _GESTURES.values())))
    return [_section_surface(section=section, spec=spec, it=it, grid=grid, parts=parts, scoring=scoring,
                             rng=rng, opening_shape=opening_shape, direction=direction != (index % 2 == 0))  # lawcheck: L028 -- alternate section directions
            for index, (section, spec) in enumerate(zip(it.sections, specs, strict=True))]
