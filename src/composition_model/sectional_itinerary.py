"""Independent sections over a seeded key route, joined by planned chromatic hinges."""

from dataclasses import replace
from pathlib import Path

from common.constants import FIGURE_FAMILY_CHORDAL
from common.domain import CadenceSpec, DramaturgicArc, FigurationSpec, GeneratedSubjectPair, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from common.section_parts import section_parts
from composition_model.base import PlanSpans
from composition_model.sectional import SectionalModel
from composition_model.sectional_itinerary_harmony import hinges
from composition_model.sectional_itinerary_layout import BODY_BARS_RANGE, layout
from composition_model.sectional_itinerary_surface import realise_sections
from planner.cadence_planner import plan_cadences
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import is_major
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


class SectionalItineraryModel(SectionalModel):
    name = "sectional_itinerary"
    required_home_mode = "minor"

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int]:
        return (4, 4)

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        assert brief.schedule_bars is None, "the itinerary determines its own length; drop --bars"
        assert not is_major(key=brief.home_key) and brief.metre == (4, 4), "the itinerary uses a minor key in 4/4"
        return layout(brief).bars

    def body_floor(self, *, brief: ResolvedBrief) -> int:
        return BODY_BARS_RANGE[0]

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int, jitter_rng: RngSource | None,
        arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        journey = layout(brief).journey()
        cadences = plan_cadences(key_journey=journey, arc=arc, body_bars=body_bars, metre=metre,
                                 scoring=scoring, templates_path=templates_path, inversion_interval=inversion_interval,
                                 cadence_rng=cadence_rng, final=self.final_cadence_request(brief=brief, scoring=scoring),
                                 continuous=True, tracer=tracer)
        return journey, cadences

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring, arc: DramaturgicArc,
        cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], total_bars: int, content_rng: RngSource,
        tracer: Tracer = NULL_TRACER, register_frame: RegisterFrame | None,
    ) -> PlanSpans:
        parts = section_parts(scoring=scoring)
        assert not parts.inner, "the itinerary requires one line and one chordal foundation"
        it = layout(brief)
        specs = [FigurationSpec(start_bar=section.start_bar, bars=len(section.roots), from_key=section.key,
                                progression=section.roots, lead_part=parts.lead, figure_family=FIGURE_FAMILY_CHORDAL)
                 for section in it.sections]
        validate_figuration_invariants(figurations=specs, cadences=cadences, total_bars=total_bars)
        grid = plan_harmonic_grid(key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=total_bars,
                                  metre=brief.metre, figurations=specs, authored=frozenset(range(1, it.bars + 1)), tracer=tracer)
        grid = hinges(grid=grid, journey=key_journey, bar=bar_length(metre=brief.metre), tracer=tracer)
        spans = realise_sections(it=it, specs=specs, grid=grid, parts=parts, scoring=scoring, rng=content_rng)
        tail = spans[-1].chordal
        assert tail is not None and len(cadences) == 1, "the final body gesture must prepare the single close"
        final = replace(cadences[-1], gather_target={voice: tail.last(voice) for voice in scoring.assignments})
        tracer.trace_decision(f"Itinerary {it.route}: {[(s.start_bar, s.texture, s.key) for s in it.sections]}")
        return PlanSpans(entries=[], episodes=[], figurations=spans, harmonic_grid=grid, cadences=[final])
