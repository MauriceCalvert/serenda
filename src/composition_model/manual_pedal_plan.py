"""A compact organ plan distilled from the processes in the BWV 565 corpus study.

The opening states and echoes the selected library subject's head. The feet enter beneath
a running figure. Runs then alternate with four-part replies and widen into the close.
The phase lengths and harmonic route are authored for the pilot.
"""

from collections import defaultdict
from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_CHORDAL
from common.constants_taxonomy import CHORD_FLOURISH_IDIOM, MANUAL_SWEEP_IDIOM, PEDAL_ENTRANCE_IDIOM
from common.domain import CadenceSpec, FigurationSpec, GeneratedSubjectPair, GestureCell, HarmonicGrid, HarmonicSlot, ResolvedBrief, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.section_parts import SectionParts, section_parts
from composition_model.manual_pedal_theme import chordal_contour, contour_run, head_line, subject_head
from composition_model.manual_chord_flourish import OpeningLayout, chord_flourish_bar, draw_chord_flourish
from composition_model.manual_pedal_opening import call_bar, chord_stack, pedal_entrance, pedal_reply, sweep_opening
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from theory.grid_harmony import slot_at
from tracer import Tracer

_PHASES: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("manual call and echo", (1, 1, 5, 1)),
    ("pedal entry and sequence", (1, 4, 6, 5)),
    ("runs and chordal replies", (1, 4, 5, 1)),
)
_QUARTER = Fraction(1, 4)
_HALF = Fraction(1, 2)
_EIGHTH = Fraction(1, 8)
_SIXTEENTH = Fraction(1, 16)
_ROOT, _THIRD, _FIFTH = range(3)


def body_length() -> int:
    return sum(len(roots) for _, roots in _PHASES)


# Each entry is a bar in the phrase. The first pedal entry is exposed, the
# third bar broadens the line, and the first and last chordal replies lead.
_PEDAL_RUNS = (
    (_HALF, (_EIGHTH,) * 4),
    (Fraction(0), (_SIXTEENTH,) * 8),
    (Fraction(0), (_EIGHTH, _EIGHTH, _QUARTER)),
    (Fraction(0), (_SIXTEENTH,) * 4 + (_EIGHTH,) * 4),
)
_CHORDAL_RUNS = (
    (_QUARTER, (_SIXTEENTH,) * 8),
    (Fraction(0), (_SIXTEENTH,) * 8),
    (Fraction(0), (_EIGHTH, _SIXTEENTH, _SIXTEENTH, _QUARTER)),
    (_HALF, ()),
)

def _accompanied(
    *, onset: Fraction, index: int, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell,
    scoring: Scoring, chordal: bool,
) -> dict[int, Line]:
    alto, tenor = parts.inner
    bass = chord_stack(slot, 2)[_ROOT]
    middle = chord_stack(slot, 3)
    upper = chord_stack(slot, 4)
    offset, rhythm = (_CHORDAL_RUNS if chordal else _PEDAL_RUNS)[index]
    exposed = not chordal and index == 0
    bass_onset = onset + _HALF if exposed else onset
    lead, lower = (), ()
    bass_end = onset + (_HALF if chordal and index == 0 else 1)
    pedal = ((bass_onset, bass_end - bass_onset, bass),)
    if exposed:
        pedal = head_line(cell=cell, key=slot.local_key, degree=1, onset=onset, octaves=(2, 3, 1),
                          instrument=scoring.assignments[parts.foundation], fragment=True) + pedal
    if chordal and index == 0:
        lower = head_line(cell=cell, key=slot.local_key, degree=1, onset=onset + _HALF, octaves=(3, 4, 2),
                          instrument=scoring.assignments[tenor], fragment=True)
    else:
        lead = contour_run(onset=onset + offset, chord=upper, contour=chordal_contour(cell),
                    reply=chordal, rhythm=rhythm)
    reply_first = chordal and offset > 0
    run_span = offset + sum(rhythm, Fraction(0))
    held = offset if reply_first else 1 - run_span
    reply_at = onset if reply_first else onset + run_span
    fifth_above = chordal and index in (0, 2)
    if held > 0:
        top = (_FIFTH if fifth_above else _ROOT) if chordal else _THIRD
        lead += ((reply_at, held, upper[top]),)
    voices = {parts.lead: lead, parts.foundation: pedal}
    if chordal:
        high, low = (_THIRD, _ROOT) if fifth_above else (_FIFTH, _THIRD)
        voices.update({alto: ((reply_at, held, middle[high]),), tenor: ((reply_at, held, middle[low]),) + lower})
    return voices


def _phase(*, spec: FigurationSpec, grid: HarmonicGrid, parts: SectionParts, name: str, phase: int,
           pair: GeneratedSubjectPair, cell: GestureCell, scoring: Scoring, idiom: str | None, flourishes: OpeningLayout) -> ChordalPlan:
    lines: dict[int, list[tuple[Fraction, Fraction, int]]] = defaultdict(list)
    strikes: list[ChordalStrike] = []
    instrument = scoring.assignments[parts.lead]
    degree = pair.subject_degrees[0]
    opening = sweep_opening(cell=cell, degree=degree, instrument=instrument, slots=tuple(
        slot_at(grid=grid, onset=Fraction(spec.start_bar + index - 1)) for index in range(spec.bars)
    )) if phase == 0 and (idiom == MANUAL_SWEEP_IDIOM or flourishes) else ()
    for index in range(spec.bars):
        onset = Fraction(spec.start_bar + index - 1)
        slot = slot_at(grid=grid, onset=onset)
        strikes.append(ChordalStrike(onset=onset, duration=Fraction(1), bass=chord_stack(slot, 2)[_ROOT], opens_slot=True))
        if phase == 0:
            voices = (chord_flourish_bar(slot=slot, figure=opening[index], parts=parts, index=index, layout=flourishes)
                      if flourishes else {parts.lead: opening[index] if opening else call_bar(
                          onset=onset, index=index, slot=slot, degree=degree, cell=cell, instrument=instrument)})
        elif idiom == PEDAL_ENTRANCE_IDIOM and phase == 1 and index == 0:
            voices = {parts.foundation: pedal_entrance(
                cell=cell, slot=slot, instrument=scoring.assignments[parts.foundation])}
        elif idiom == PEDAL_ENTRANCE_IDIOM and phase == 1 and index == 1:
            voices = pedal_reply(onset=onset, slot=slot, parts=parts, cell=cell)
        else:
            voices = _accompanied(onset=onset, index=index, slot=slot, parts=parts, cell=cell,
                                  scoring=scoring, chordal=phase == 2)
        for part, line in voices.items():
            lines[part].extend(line)
    return ChordalPlan(witness=name, strikes=tuple(strikes), lines={p: tuple(sorted(line)) for p, line in lines.items()},
                       suspensions=(), cost=0, tried=0, fallbacks=())


def plan_manual_pedal(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, scoring: Scoring, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
    total_bars: int, content_rng: RngSource, tracer: Tracer,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    assert brief.metre == (4, 4), f"manual and pedal sections are authored in 4/4, got {brief.metre}"
    parts = section_parts(scoring=scoring)
    specs: list[FigurationSpec] = []
    bar = 1
    for _, roots in _PHASES:
        specs.append(FigurationSpec(start_bar=bar, bars=len(roots), from_key=brief.home_key,
                                   progression=roots, lead_part=parts.lead, figure_family=FIGURE_FAMILY_CHORDAL))
        bar += len(roots)
    validate_figuration_invariants(figurations=specs, cadences=cadences, total_bars=total_bars)
    grid = plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=total_bars,
        metre=brief.metre, figurations=specs, applied_dominants=False,
        authored=frozenset(range(1, bar)), tracer=tracer)
    cell = subject_head(pair)
    tracer.trace_decision(f"L2s Organ call from {pair.source_stem}: intervals {cell.intervals}, rhythm {cell.durations}")
    flourishes = draw_chord_flourish(rng=content_rng) if brief.idiom == CHORD_FLOURISH_IDIOM else ()
    if flourishes:
        tracer.trace_decision(f"L2s Chord and flourish opening: chord durations by bar {flourishes}")
    return [replace(spec, chordal=_phase(spec=spec, grid=grid, parts=parts,
                                         name="continuous manual sweep" if brief.idiom == MANUAL_SWEEP_IDIOM and i == 0 else name, phase=i,
                                         pair=pair, cell=cell, scoring=scoring, idiom=brief.idiom, flourishes=flourishes))
            for i, (spec, (name, _)) in enumerate(zip(specs, _PHASES, strict=True))], grid
