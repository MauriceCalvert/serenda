"""Continuous variations over a frozen bass, followed by the common final cadence."""

from dataclasses import replace

from common.constants import FIGURE_FAMILY_CHORDAL
from common.domain import CadenceSpec, DramaturgicArc, FigurationSpec, GeneratedSubjectPair, ResolvedBrief, Scoring
from common.domain_ground import PlannedGround
from common.domain_register import RegisterFrame
from common.section_parts import section_parts
from composition_model.base import CompositionModel, PlanSpans
from composition_model.ground_variation_form import BODY_BARS_RANGE, cycle_count, ground_for
from composition_model.ground_variation_plan import variation_spans
from composition_model.sectional import SectionalModel
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


class GroundVariationModel(SectionalModel):
    name = "ground_variation"
    required_home_mode = "minor"
    plan_spine = CompositionModel.plan_spine

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        assert brief.schedule_bars is None, f"{brief.genre}: the ground owns its cycle lengths; drop --bars"
        return cycle_count(brief.seed) * len(brief.ground_degrees)

    def body_floor(self, *, brief: ResolvedBrief) -> int:
        return BODY_BARS_RANGE[0]

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> None:
        return None

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring, arc: DramaturgicArc,
        cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], total_bars: int, content_rng: RngSource,
        tracer: Tracer = NULL_TRACER, register_frame: RegisterFrame | None,
    ) -> PlanSpans:
        parts = section_parts(scoring=scoring)
        assert len(parts.inner) in (1, 2), "the ground variation requires two or three upper parts and one foundation"
        assert key_journey == [(1, brief.home_key)], "the ground variation requires a single home key"
        assert len(cadences) == 1, "the ground variation requires a single terminal cadence"
        degrees = brief.ground_degrees
        bar = bar_length(metre=brief.metre)
        ground: PlannedGround = ground_for(brief=brief, bar=bar, voice=parts.foundation, scoring=scoring)
        specs = [FigurationSpec(start_bar=1 + cycle * len(degrees), bars=len(degrees),
                                from_key=brief.home_key, progression=degrees, lead_part=parts.lead,
                                figure_family=FIGURE_FAMILY_CHORDAL) for cycle in range(ground.cycles + 1)]
        validate_figuration_invariants(figurations=specs, cadences=cadences, total_bars=total_bars)
        grid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=total_bars,
            metre=brief.metre, figurations=specs, applied_dominants=False,
            authored=frozenset(range(1, self.body_bars(brief=brief) + 1)), tracer=tracer)
        spans = variation_spans(specs=specs, ground=ground, grid=grid, parts=parts, scoring=scoring, rng=content_rng)
        tail = spans[-1].chordal
        assert tail is not None, "the full ground and upper parts must lead into the close"
        final = replace(cadences[-1], gather_target={voice: tail.last(voice) for voice in scoring.assignments})
        tracer.trace_decision(f"Ground: part {ground.voice}, {ground.cycles} cycles of {ground.motif}, exact")
        return PlanSpans(entries=[], episodes=[], figurations=spans, harmonic_grid=grid,
                         cadences=[final], ground=ground)
