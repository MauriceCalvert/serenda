"""Plan the manual textures and the bass cycle in whole-note units."""

from collections import defaultdict
from dataclasses import replace
from fractions import Fraction
from itertools import accumulate, pairwise

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.domain_ground import PlannedGround
from common.domain_model_parts import PITCH_CLASSES
from common.section_parts import SectionParts
from composition_model.ground_variation_form import _CYCLE_BARS
from composition_model.ground_variation_seat import seat_manuals
from composition_model.ground_variation_support import support_line
from rng import RngSource
from theory.grid_harmony import slot_at

# Integer weights subdivide one bar. The cell's accent is preserved when another manual answers it.
_BROAD = ((2, 1), (1, 2))
_FLOWING = ((2, 1, 1, 2), (1, 1, 2, 2), (2, 2, 1, 1))
_QUICK = ((1, 1, 1, 1, 1, 1), (1, 1, 2, 1, 1))
_PEDAL_SOLO, _MANUAL_ENTRY, _TWO_MANUALS, _ANSWER = range(4)


def _figure(*, onset: Fraction, bar: Fraction, pitches: tuple[int, ...], rhythm: tuple[int, ...]) -> Line:
    unit = bar / sum(rhythm)
    return tuple((onset + sum(rhythm[:index]) * unit, weight * unit, pitches[index % len(pitches)])  # lawcheck: L028 -- index wraps within the pitch cell
                 for index, weight in enumerate(rhythm))


def _manuals(
    *, cycle: int, cycles: int, bar_index: int, event: tuple[Fraction, Fraction, int],
    grid: HarmonicGrid, rhythm: tuple[int, ...], turn: bool, upper_high: int, divisions: int,
) -> tuple[Line, Line]:
    onset, bar, bass = event
    slot = slot_at(grid=grid, onset=onset)
    assert bass % PITCH_CLASSES == slot.root_pc, f"ground and harmony disagree at {onset}"  # lawcheck: L028
    root, third, fifth = sorted(bass + (pc - slot.root_pc) % PITCH_CLASSES for pc in slot.chord_pcs)  # lawcheck: L028
    inner_root, inner_third, inner_fifth = (pitch + PITCH_CLASSES for pitch in (root, third, fifth))
    top_root = inner_root + PITCH_CLASSES
    top_fifth = inner_fifth + PITCH_CLASSES
    top_third = inner_third + PITCH_CLASSES
    if cycle == _PEDAL_SOLO:
        return (), ()
    if cycle == _MANUAL_ENTRY:
        top = (inner_third, inner_fifth) if not turn else (inner_fifth, top_root)
        return _figure(onset=onset, bar=bar, pitches=top, rhythm=rhythm), ()
    if cycle == cycles - 1:
        # Thin to the dominant; the common close follows the last complete cycle.
        if bar_index == _CYCLE_BARS - 1:
            return ((onset, bar, inner_third),), ((onset, bar, inner_root),)
        if turn:
            return ((onset, bar, top_root),), ((onset, bar, inner_third),)
        return ((onset, bar, inner_fifth),), ((onset, bar, inner_third),)
    if cycle == _ANSWER:
        third_over = bar_index % 2 == 0 and top_third <= upper_high  # lawcheck: L028 -- alternate bars
        top = top_third if third_over else inner_fifth
        peak = inner_fifth if third_over else inner_third
        pitches = (inner_root, inner_third, peak, inner_third) if third_over else (inner_third, inner_root)
        return ((onset, bar, top),), _figure(onset=onset, bar=bar, pitches=pitches, rhythm=rhythm)
    peak = top_fifth if cycle == cycles - 2 and top_fifth <= upper_high else top_third
    contour = _phrase_contour(bar_index=bar_index, lower=inner_fifth, middle=top_root, peak=peak, turn=turn)
    entry, length = _support_shape(cycle, divisions)
    return _figure(onset=onset, bar=bar, pitches=contour, rhythm=rhythm), ((onset + bar * entry / divisions, bar * length / divisions, inner_third),)


def _support_shape(cycle: int, divisions: int) -> tuple[int, int]:
    shapes = ((1, divisions - 1), (1, 1), (divisions - 1, 1))
    return (0, divisions) if cycle <= _TWO_MANUALS else shapes[cycle % 3]  # lawcheck: L028 -- cycle selects shape


def _cycle_rhythm(index: int, count: int, ternary: bool, rng: RngSource) -> tuple[int, ...]:
    menu = _BROAD if index <= _TWO_MANUALS else _QUICK if index >= count - 3 else _FLOWING
    rhythm = rng.choice(menu)
    if ternary:
        return rhythm
    total = sum(rhythm)
    subdivided = 1 << (total - 1).bit_length()
    cuts = (0, *(round(Fraction(acc * subdivided, total)) for acc in accumulate(rhythm)))
    return tuple(end - start for start, end in pairwise(cuts))


def _phrase_contour(*, bar_index: int, lower: int, middle: int, peak: int, turn: bool) -> tuple[int, ...]:
    """Rise through the first half of the statement and answer with a descent."""
    opening = (lower, middle, lower, middle) if turn else (lower, lower, middle, lower)
    return (opening, (middle, peak, middle, peak), (peak, middle, peak, middle),
            (middle, lower, middle, lower))[bar_index]


def variation_spans(
    *, specs: list[FigurationSpec], ground: PlannedGround, grid: HarmonicGrid, parts: SectionParts,
    scoring: Scoring, rng: RngSource,
) -> list[FigurationSpec]:
    spans: list[FigurationSpec] = []
    ternary = all((duration / 3).denominator.bit_count() == 1 for _, duration, _ in ground.motif)
    divisions = 3 if ternary else 4
    opening = tuple((onset, duration * (divisions - 1) / divisions, pitch) for onset, duration, pitch in ground.motif)
    events = iter(opening + ground.events())
    upper_inst = scoring.assignments[parts.lead]
    inner_inst = scoring.assignments[parts.inner[0]]
    for index, spec in enumerate(specs):
        lines: dict[int, list[tuple[Fraction, Fraction, int]]] = defaultdict(list)
        rhythm = _cycle_rhythm(index, len(specs), ternary, rng)
        reverse = rng.choice((False, True))
        for bar_index in range(spec.bars):
            event = next(events)
            lines[parts.foundation].append(event)
            upper, inner = _manuals(cycle=index, cycles=len(specs), bar_index=bar_index, event=event,
                                    grid=grid, rhythm=rhythm, turn=(bar_index % 2 == 0) != reverse,  # lawcheck: L028 -- alternate bars
                                    upper_high=upper_inst.sounding_high, divisions=divisions)
            upper, inner = seat_manuals(upper=upper, inner=inner, bass=event[2],
                                        upper_instrument=upper_inst, inner_instrument=inner_inst)
            lines[parts.lead].extend(upper)
            lines[parts.inner[0]].extend(inner)
            if len(parts.inner) == 2 and inner:
                support = parts.inner[1]
                lines[support].extend(support_line(event=event, upper=upper, inner=inner,
                                                   slot=slot_at(grid=grid, onset=event[0]),
                                                   instrument=scoring.assignments[support],
                                                   answer=upper[(index + bar_index) % len(upper)],  # lawcheck: L028 -- rotate the answering accent
                                                   closing=index == len(specs) - 1))
        chordal = ChordalPlan(witness=f"ground cycle {index + 1}",
                             strikes=tuple(ChordalStrike(*event, opens_slot=True) for event in lines[parts.foundation]),
                             lines={voice: tuple(notes) for voice, notes in lines.items() if notes},
                             suspensions=(), cost=0, tried=0, fallbacks=())
        lead = parts.foundation if index == _PEDAL_SOLO else parts.inner[0] if index == _ANSWER else parts.lead
        spans.append(replace(spec, chordal=chordal, lead_part=lead))
    assert next(events, None) is None, "variation spans did not consume the complete ground"
    return spans
