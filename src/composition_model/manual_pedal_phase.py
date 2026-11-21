"""Realize opening, handoff, and body phases of an organ toccata."""

from collections import defaultdict
from fractions import Fraction

from common.constants_taxonomy import MANUAL_SWEEP_IDIOM
from common.domain import FigurationSpec, GeneratedSubjectPair, GestureCell, HarmonicGrid, Scoring
from common.domain_chordal import ChordalPlan, ChordalStrike, Line
from common.section_parts import SectionParts
from composition_model.manual_pedal_theme import countersubject_head
from composition_model.manual_chord_flourish import OpeningLayout, split_manual_grips
from composition_model.manual_acceleration import manual_bar_slots, manual_strike
from composition_model.manual_opening_release import validate_opening_release
from composition_model.manual_excursion import Excursion
from composition_model.manual_handoff_rules import BodyEntry, Continuation, OpeningArrival
from composition_model.manual_opening_route import opening_bar, opening_sweep
from composition_model.manual_pedal_form import RunProfile
from composition_model.manual_suspension import prepare_upper, suspension_at
from composition_model.manual_pedal_body_bar import plan_body_bar
from theory.grid_harmony import slot_at


def _opening(
    *, spec: FigurationSpec, grid: HarmonicGrid, cell: GestureCell, degree: int, scoring: Scoring,
    targets: tuple[int, ...], handoff: OpeningArrival, phase: int, pedal_solo: bool,
    idiom: str | None, flourishes: OpeningLayout,
) -> tuple[Line, ...]:
    return opening_sweep(spec=spec, grid=grid, cell=cell, degree=degree, scoring=scoring,
                            targets=targets, handoff=handoff
                            ) if phase == 0 and (pedal_solo or idiom == MANUAL_SWEEP_IDIOM
                                                  or (flourishes and handoff.continuation is not Continuation.RECITATIVE)
                                                  or handoff.continuation in (Continuation.REPEATED_NOTE, Continuation.TRILL,
                                                                              Continuation.REGISTER_OPPOSITION, Continuation.CHROMATIC_DESCENT)) else ()


def _finish_phase(
    *, spec: FigurationSpec, grid: HarmonicGrid, parts: SectionParts, name: str, phase: int,
    handoff: OpeningArrival, lines: dict[int, list[tuple[Fraction, Fraction, int]]],
    strikes: list[ChordalStrike],
) -> ChordalPlan:
    suspensions = (suspension_at(slot=slot_at(grid=grid, onset=Fraction(spec.start_bar - 1)), part=parts.lead),) if (
        phase == 1 and handoff.carry_upper) else ()
    planned_lines, struck = split_manual_grips(voices=lines, lead=parts.lead)
    planned = ChordalPlan(witness=name, strikes=tuple(strikes), lines=planned_lines, struck=struck,
                       suspensions=suspensions, cost=0, tried=0, fallbacks=())
    if phase == 0:
        validate_opening_release(opening=planned, boundary=Fraction(spec.start_bar + spec.bars - 1),
                                 carry_part=parts.lead if handoff.carry_upper else None)
    return planned


def plan_phase(*, spec: FigurationSpec, grid: HarmonicGrid, parts: SectionParts, name: str, phase: int,
           pair: GeneratedSubjectPair, cell: GestureCell, degree: int, scoring: Scoring, idiom: str | None, flourishes: OpeningLayout, imitation_delay: Fraction | None,
           targets: tuple[int, ...], handoff: OpeningArrival, phrase: tuple[str, tuple[BodyEntry, ...]],
           profiles: tuple[RunProfile, ...], excursions: dict[Fraction, Excursion]) -> ChordalPlan:
    lines: dict[int, list[tuple[Fraction, Fraction, int]]] = defaultdict(list)
    strikes: list[ChordalStrike] = []
    opening = _opening(spec=spec, grid=grid, cell=cell, degree=degree, scoring=scoring,
                       targets=targets, handoff=handoff, phase=phase, pedal_solo=handoff.continuation is Continuation.PEDAL_SWEEP,
                       idiom=idiom, flourishes=flourishes)
    companion_cell = countersubject_head(pair, subject=cell) if phase == 2 else cell
    cursor = 0
    for index in range(spec.bars):
        onset = Fraction(spec.start_bar + index - 1)
        slot, following = manual_bar_slots(grid=grid, onset=onset)
        strikes.extend(map(manual_strike, (slot, following) if following else (slot,)))
        if phase == 0 and handoff.continuation is Continuation.PEDAL_SWEEP:
            voices = {spec.lead_part: opening[index]}
        elif phase == 0:
            voices = opening_bar(slot=slot, index=index, parts=parts, cell=cell, degree=degree, scoring=scoring,
                                 sweep=opening, flourishes=flourishes, imitation_delay=imitation_delay,
                                 continuation=handoff.continuation, target=targets[index])
        else:
            route, entries = (handoff.name, handoff.body) if phase == 1 else phrase
            if index < cursor:
                continue
            excursion = excursions.get(onset) if phase == 2 else None
            if excursion is not None:
                cursor = index + excursion.bars
                for part, line in excursion.lines.items():
                    lines[part].extend(line)
                continue
            voices, cursor = plan_body_bar(
                grid=grid, parts=parts, scoring=scoring, index=index, onset=onset, slot=slot, following=following,
                route=route, entries=entries, cell=cell, companion_cell=companion_cell, degree=degree,
                leading=lines.get(parts.lead), chordal=phase == 2, profile=profiles[index], cursor=cursor)
        if phase == 0 and handoff.carry_upper and index == spec.bars - 1:
            voices = prepare_upper(voices=voices, slot=slot, parts=parts)
        for part, line in voices.items():
            lines[part].extend(line)
    return _finish_phase(spec=spec, grid=grid, parts=parts, name=name, phase=phase,
                         handoff=handoff, lines=lines, strikes=strikes)
