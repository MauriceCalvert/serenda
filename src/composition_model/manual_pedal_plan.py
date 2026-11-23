"""A compact organ plan distilled from the processes in the BWV 565 corpus study.

The opening states and echoes the selected library subject's head. The feet enter beneath
a running figure. Runs then alternate with four-part replies and widen into the close.
The seed draws phase lengths, harmonic roots and running rhythms.
"""

from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_CHORDAL
from common.domain import CadenceSpec, FigurationSpec, GeneratedSubjectPair, HarmonicGrid, ResolvedBrief, Scoring
from common.section_parts import SectionParts, section_parts
from composition_model.manual_pedal_theme import subject_head
from composition_model.manual_development_rules import draw_lead_phrase
from composition_model.manual_pedal_phase import plan_phase
from composition_model.manual_acceleration import reply_grid
from composition_model.manual_excursion import plan_excursions
from composition_model.manual_prize_plan import plan_prize_blocks
from composition_model.manual_prize_rules import BodyPhrase, draw_body_layout, prize_work
from composition_model.manual_body_development import development_sequence
from composition_model.manual_handoff_rules import BodyEntry, Continuation, OpeningArrival, describe_handoff, draw_handoff
from composition_model.manual_opening_route import draw_opening_layout, opening_witness
from composition_model.manual_pedal_form import MANUAL_PEDAL_METRE, draw_run_profile, harmonic_sections
from composition_model.manual_suspension import join_carried_spans
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import Tracer


def _realize_phases(
    *, specs: list[FigurationSpec], phases: tuple[tuple[str, tuple[int, ...]], ...], grid: HarmonicGrid,
    pair: GeneratedSubjectPair, parts: SectionParts, scoring: Scoring, handoff: OpeningArrival,
    phrase: tuple[str, tuple[BodyEntry, ...]], lead_entries: tuple[BodyEntry, ...],
    layout: tuple[BodyPhrase, ...], development: tuple[tuple[str, tuple[BodyEntry, ...]], ...],
    brief: ResolvedBrief, content_rng: RngSource, tracer: Tracer,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    excursions, grid = plan_excursions(
        pair=pair, grid=grid, entries=phrase[1], start_bar=specs[-1].start_bar,
        scoring=scoring, parts=parts, seed=brief.seed, tracer=tracer)
    phrase_start = Fraction(specs[-1].start_bar - 1 + len(lead_entries))
    for planned, (_, entries) in zip(layout, development, strict=True):
        if planned.blocks:
            prize_spans, grid = plan_prize_blocks(
                blocks=planned.blocks, start=phrase_start, pair=pair, grid=grid,
                parts=parts, scoring=scoring, seed=brief.seed, tracer=tracer)
            excursions.update(prize_spans)
        if planned.name == "prize_closure":
            tracer.trace_decision(f"L2s Organ prize closure: bar {phrase_start + 1}, {len(entries)} bars before final")
        phrase_start += len(entries)
    cell = subject_head(pair)
    tracer.trace_decision(f"L2s Organ call from {pair.source_stem}: intervals {cell.intervals}, rhythm {cell.durations}")
    flourishes, imitation_delay, targets = draw_opening_layout(cell=cell, idiom=brief.idiom, bars=specs[0].bars, handoff=handoff, rng=content_rng, tracer=tracer)
    spans = [replace(spec, chordal=plan_phase(spec=spec, grid=grid, parts=parts,
                                         name=opening_witness(name=name, phase=i, idiom=brief.idiom, handoff=handoff), phase=i,
                                         pair=pair, cell=cell, degree=pair.subject_degrees[0], scoring=scoring, idiom=brief.idiom, flourishes=flourishes, imitation_delay=imitation_delay, targets=targets, handoff=handoff, phrase=phrase, excursions=excursions,
                                         profiles=tuple(draw_run_profile(index=index, chordal=i == 2, rng=content_rng)
                                                        for index in range(spec.bars)) if i else ()))
            for i, (spec, (name, _)) in enumerate(zip(specs, phases, strict=True))]
    return (join_carried_spans(spans) if handoff.carry_upper else spans), grid


def plan_manual_pedal(
    *, brief: ResolvedBrief, pair: GeneratedSubjectPair, scoring: Scoring, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
    total_bars: int, content_rng: RngSource, tracer: Tracer,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    assert brief.metre == MANUAL_PEDAL_METRE, f"manual and pedal sections are authored in 4/4, got {brief.metre}"
    parts = section_parts(scoring=scoring)
    specs: list[FigurationSpec] = []
    bar = 1
    handoff = draw_handoff(idiom=brief.idiom, rng=content_rng)
    tracer.trace_decision(f"L2s Organ opening handoff: {describe_handoff(handoff)}")
    phases = harmonic_sections(brief=brief, handoff=handoff, rng=content_rng, tracer=tracer)
    lead_phrase, lead_entries = draw_lead_phrase(seed=brief.seed)
    layout = draw_body_layout(brief)
    development = development_sequence(
        phrases=tuple((p.name, p.entries) for p in layout), journey=key_journey,
        start_bar=1 + sum(len(roots) for _, roots in phases[:-1]) + len(lead_entries),
        seed=brief.seed, tracer=tracer)
    for name, entries in ((lead_phrase, lead_entries), *development):
        tracer.trace_decision(f"L2s Organ body phrase {name}: {tuple(event.degree for event in entries)}")
    phrase = ("organ body", lead_entries + tuple(event for _, entries in development for event in entries))
    for index, (_, roots) in enumerate(phases):
        if index == len(phases) - 1:
            entries = phrase[1]
            authored_roots = tuple(event.degree for event in entries if event.degree is not None)
            assert len(authored_roots) == len(entries), "organ body entries need harmonic roots"
            roots = authored_roots if prize_work(brief) else authored_roots + roots[len(lead_entries):]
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
    return _realize_phases(
        specs=specs, phases=phases, grid=grid, pair=pair, parts=parts, scoring=scoring, handoff=handoff,
        phrase=phrase, lead_entries=lead_entries, layout=layout, development=development, brief=brief,
        content_rng=content_rng, tracer=tracer)
