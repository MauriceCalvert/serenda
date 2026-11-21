"""A compact organ plan distilled from the processes in the BWV 565 corpus study.

The opening states and echoes the selected library subject's head. The feet enter beneath
a running figure. Runs then alternate with four-part replies and widen into the close.
The seed draws phase lengths, harmonic roots and running rhythms.
"""

from collections import defaultdict
from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_CHORDAL
from common.constants_taxonomy import MANUAL_SWEEP_IDIOM
from common.domain import CadenceSpec, FigurationSpec, GeneratedSubjectPair, GestureCell, HarmonicGrid, HarmonicSlot, ResolvedBrief, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.section_parts import SectionParts, section_parts
from composition_model.manual_pedal_theme import chordal_contour, contour_run, head_line, subject_head
from composition_model.manual_chord_flourish import OpeningLayout, split_manual_grips
from composition_model.manual_acceleration import manual_bar_slots, manual_strike, reply_grid
from composition_model.manual_handoff import handoff_bar, validate_opening_release
from composition_model.manual_handoff_rules import Continuation, OpeningArrival, describe_handoff, draw_handoff
from composition_model.manual_opening_route import draw_opening_layout, opening_bar, opening_sweep, opening_witness
from composition_model.manual_pedal_form import RunProfile, draw_run_profile, harmonic_sections
from composition_model.manual_pedal_opening import chord_stack
from composition_model.manual_suspension import join_carried_spans, prepare_upper, suspension_at
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from theory.grid_harmony import slot_at
from tracer import Tracer

_HALF = Fraction(1, 2)
_ROOT, _THIRD, _FIFTH = range(3)


def _accompanied(
    *, onset: Fraction, index: int, slot: HarmonicSlot, parts: SectionParts, cell: GestureCell,
    scoring: Scoring, chordal: bool, run_profile: RunProfile,
) -> dict[int, Line]:
    alto, tenor = parts.inner
    bass = chord_stack(slot, 2)[_ROOT]
    middle = chord_stack(slot, 3)
    upper = chord_stack(slot, 4)
    offset, rhythm, fifth_above = run_profile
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
    if held > 0:
        top = (_FIFTH if fifth_above else _ROOT) if chordal else _THIRD
        lead += ((reply_at, held, upper[top]),)
    voices = {parts.lead: lead, parts.foundation: pedal}
    if chordal:
        high, low = (_THIRD, _ROOT) if fifth_above else (_FIFTH, _THIRD)
        voices.update({alto: ((reply_at, held, middle[high]),), tenor: ((reply_at, held, middle[low]),) + lower})
    return voices


def _phase(*, spec: FigurationSpec, grid: HarmonicGrid, parts: SectionParts, name: str, phase: int,
           pair: GeneratedSubjectPair, cell: GestureCell, scoring: Scoring, idiom: str | None, flourishes: OpeningLayout, imitation_delay: Fraction | None,
           targets: tuple[int, ...], handoff: OpeningArrival, profiles: tuple[RunProfile, ...]) -> ChordalPlan:
    lines: dict[int, list[tuple[Fraction, Fraction, int]]] = defaultdict(list)
    strikes: list[ChordalStrike] = []
    pedal_solo = handoff.continuation is Continuation.PEDAL_SWEEP
    degree = pair.subject_degrees[0]
    opening = opening_sweep(spec=spec, grid=grid, cell=cell, degree=degree, scoring=scoring,
                            targets=targets, handoff=handoff
                            ) if phase == 0 and (pedal_solo or idiom == MANUAL_SWEEP_IDIOM
                                                  or (flourishes and handoff.continuation is not Continuation.RECITATIVE)
                                                  or handoff.continuation in (Continuation.REPEATED_NOTE, Continuation.TRILL,
                                                                              Continuation.REGISTER_OPPOSITION, Continuation.CHROMATIC_DESCENT)) else ()
    for index in range(spec.bars):
        onset = Fraction(spec.start_bar + index - 1)
        slot, following = manual_bar_slots(grid=grid, onset=onset)
        strikes.extend(map(manual_strike, (slot, following) if following else (slot,)))
        if phase == 0 and pedal_solo:
            voices = {spec.lead_part: opening[index]}
        elif phase == 0:
            voices = opening_bar(slot=slot, index=index, parts=parts, cell=cell, degree=degree, scoring=scoring,
                                 sweep=opening, flourishes=flourishes, imitation_delay=imitation_delay,
                                 continuation=handoff.continuation, target=targets[index])
        else:
            arrival = handoff_bar(handoff=handoff, index=index, slot=slot, cell=cell, degree=degree,
                                  parts=parts, scoring=scoring, following=following) if phase == 1 else None
            voices = arrival if arrival is not None else _accompanied(
                onset=onset, index=index, slot=slot, parts=parts, cell=cell, scoring=scoring,
                chordal=phase == 2, run_profile=profiles[index])
        if phase == 0 and handoff.carry_upper and index == spec.bars - 1:
            voices = prepare_upper(voices=voices, slot=slot, parts=parts)
        for part, line in voices.items():
            lines[part].extend(line)
    suspensions = (suspension_at(slot=slot_at(grid=grid, onset=Fraction(spec.start_bar - 1)), part=parts.lead),) if (
        phase == 1 and handoff.carry_upper) else ()
    planned_lines, struck = split_manual_grips(voices=lines, lead=parts.lead)
    planned = ChordalPlan(witness=name, strikes=tuple(strikes), lines=planned_lines, struck=struck,
                       suspensions=suspensions, cost=0, tried=0, fallbacks=())
    if phase == 0:
        validate_opening_release(opening=planned, boundary=Fraction(spec.start_bar + spec.bars - 1),
                                 carry_part=parts.lead if handoff.carry_upper else None)
    return planned


def plan_manual_pedal(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, scoring: Scoring, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
    total_bars: int, content_rng: RngSource, tracer: Tracer,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    assert brief.metre == (4, 4), f"manual and pedal sections are authored in 4/4, got {brief.metre}"
    parts = section_parts(scoring=scoring)
    specs: list[FigurationSpec] = []
    bar = 1
    handoff = draw_handoff(idiom=brief.idiom, rng=content_rng)
    tracer.trace_decision(f"L2s Organ opening handoff: {describe_handoff(handoff)}")
    phases = harmonic_sections(brief=brief, key_journey=key_journey, handoff=handoff, rng=content_rng, tracer=tracer)
    for index, (_, roots) in enumerate(phases):
        lead = parts.foundation if index == 0 and handoff.continuation is Continuation.PEDAL_SWEEP else parts.lead
        specs.append(FigurationSpec(start_bar=bar, bars=len(roots), from_key=brief.home_key,
                                   progression=roots, lead_part=lead, figure_family=FIGURE_FAMILY_CHORDAL))
        bar += len(roots)
    validate_figuration_invariants(figurations=specs, cadences=cadences, total_bars=total_bars)
    grid = plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=total_bars,
        metre=brief.metre, figurations=specs, applied_dominants=False,
        authored=frozenset(range(1, bar)), tracer=tracer)
    grid = reply_grid(grid=grid, first_bar=specs[1].start_bar, handoff=handoff, tracer=tracer)
    cell = subject_head(pair)
    tracer.trace_decision(f"L2s Organ call from {pair.source_stem}: intervals {cell.intervals}, rhythm {cell.durations}")
    flourishes, imitation_delay, targets = draw_opening_layout(cell=cell, idiom=brief.idiom, bars=specs[0].bars, handoff=handoff, rng=content_rng, tracer=tracer)
    spans = [replace(spec, chordal=_phase(spec=spec, grid=grid, parts=parts,
                                         name=opening_witness(name=name, phase=i, idiom=brief.idiom, handoff=handoff), phase=i,
                                         pair=pair, cell=cell, scoring=scoring, idiom=brief.idiom, flourishes=flourishes, imitation_delay=imitation_delay, targets=targets, handoff=handoff,
                                         profiles=tuple(draw_run_profile(index=index, chordal=i == 2, rng=content_rng)
                                                        for index in range(spec.bars)) if i else ()))
            for i, (spec, (name, _)) in enumerate(zip(specs, phases, strict=True))]
    return (join_carried_spans(spans) if handoff.carry_upper else spans), grid
