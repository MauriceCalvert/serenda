"""Plan the manual textures and the bass cycle in whole-note units."""

from collections import defaultdict
from dataclasses import replace
from fractions import Fraction
from random import Random

from common.domain import FigurationSpec, HarmonicGrid, ResolvedBrief, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.domain_ground import PlannedGround
from common.domain_model_parts import PITCH_CLASSES
from common.section_parts import SectionParts
from rng import RngSource
from theory.grid_harmony import slot_at
from theory.harmony_scale import MINOR_SCALE_ST, parse_key

_CYCLE_BARS = 4
_CYCLE_COUNTS = (7, 8, 9)
_FORM_SALT = 481737
BODY_BARS_RANGE = (min(_CYCLE_COUNTS) * _CYCLE_BARS, max(_CYCLE_COUNTS) * _CYCLE_BARS)

# Integer weights subdivide one bar. The cell's accent is preserved when another manual answers it.
_BROAD = ((2, 1), (1, 2))
_FLOWING = ((2, 1, 1, 2), (1, 1, 2, 2), (2, 2, 1, 1))
_QUICK = ((1, 1, 1, 1, 1, 1), (1, 1, 2, 1, 1))
_PEDAL_SOLO, _MANUAL_ENTRY, _TWO_MANUALS, _ANSWER = range(4)


def cycle_count(seed: int) -> int:
    return Random(seed + _FORM_SALT).choice(_CYCLE_COUNTS)


def ground_for(*, brief: ResolvedBrief, bar: Fraction, voice: int, scoring: Scoring) -> PlannedGround:
    tonic_pc, mode = parse_key(key=brief.home_key)
    degrees = brief.ground_degrees
    assert mode == "minor", "this descending ground requires a minor home key"
    assert len(degrees) == _CYCLE_BARS and degrees[0] == 1 and all(
        a > b for a, b in zip(degrees[1:], degrees[2:])
    ), "declare a four-bar descending ground beginning on the tonic"
    offsets = (0, *(MINOR_SCALE_ST[d - 1] - PITCH_CLASSES for d in degrees[1:]))
    low, high = scoring.voice_compass()[voice]
    seats = [tonic for tonic in range(low, high + 1) if tonic % PITCH_CLASSES == tonic_pc
             and low <= tonic + min(offsets)]  # lawcheck: L028 -- octave-class seat
    assert seats, f"ground {degrees} cannot fit the foundation compass {low}..{high} in {brief.home_key}"
    tonic = min(seats, key=lambda pitch: abs(2 * pitch - low - high))
    return PlannedGround(voice=voice, start=bar * len(degrees), period=bar * len(degrees),
                         cycles=cycle_count(brief.seed) - 1,
                         motif=tuple((index * bar, bar, tonic + step) for index, step in enumerate(offsets)))


def _figure(*, onset: Fraction, bar: Fraction, pitches: tuple[int, ...], rhythm: tuple[int, ...]) -> Line:
    unit = bar / sum(rhythm)
    return tuple((onset + sum(rhythm[:index]) * unit, weight * unit, pitches[index % len(pitches)])  # lawcheck: L028 -- index wraps within the pitch cell
                 for index, weight in enumerate(rhythm))


def _manuals(
    *, cycle: int, cycles: int, bar_index: int, event: tuple[Fraction, Fraction, int],
    grid: HarmonicGrid, rhythm: tuple[int, ...], turn: bool, upper_high: int,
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
    entry, length = (0, 3) if cycle <= _TWO_MANUALS else ((1, 2), (1, 1), (2, 1))[cycle % 3]  # lawcheck: L028 -- cycle index selects its support shape
    return _figure(onset=onset, bar=bar, pitches=contour, rhythm=rhythm), ((onset + bar * entry / 3, bar * length / 3, inner_third),)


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
    opening = tuple((onset, duration * 2 / 3, pitch) for onset, duration, pitch in ground.motif)
    events = iter(opening + ground.events())
    _, upper_high = scoring.voice_compass()[parts.lead]
    for index, spec in enumerate(specs):
        lines: dict[int, list[tuple[Fraction, Fraction, int]]] = defaultdict(list)
        strikes: list[ChordalStrike] = []
        menu = _BROAD if index <= _TWO_MANUALS else _QUICK if index >= len(specs) - 3 else _FLOWING
        rhythm = rng.choice(menu)
        reverse = rng.choice((False, True))
        for bar_index in range(spec.bars):
            event = next(events)
            lines[parts.foundation].append(event)
            strikes.append(ChordalStrike(*event, opens_slot=True))
            upper, inner = _manuals(cycle=index, cycles=len(specs), bar_index=bar_index, event=event,
                                    grid=grid, rhythm=rhythm, turn=(bar_index % 2 == 0) != reverse,  # lawcheck: L028 -- alternate bars
                                    upper_high=upper_high)
            lines[parts.lead].extend(upper)
            lines[parts.inner[0]].extend(inner)
        chordal = ChordalPlan(witness=f"ground cycle {index + 1}", strikes=tuple(strikes),
                             lines={voice: tuple(notes) for voice, notes in lines.items() if notes},
                             suspensions=(), cost=0, tried=0, fallbacks=())
        lead = parts.foundation if index == _PEDAL_SOLO else parts.inner[0] if index == _ANSWER else parts.lead
        spans.append(replace(spec, chordal=chordal, lead_part=lead))
    assert next(events, None) is None, "variation spans did not consume the complete ground"
    return spans
