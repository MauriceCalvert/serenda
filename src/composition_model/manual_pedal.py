"""Manual passagework, pedal entry and chordal answers for one organist."""

from dataclasses import replace

from common.close_order import close_parts
from common.domain import CadenceSpec, DramaturgicArc, GeneratedSubjectPair, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from composition_model.base import CompositionModel, PlanSpans
from composition_model.manual_pedal_form import section_lengths
from composition_model.manual_pedal_plan import plan_manual_pedal
from composition_model.sectional import SectionalModel
from planner.cadence_final_draw import FinalCadenceRequest
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from tracer import NULL_TRACER, Tracer


class ManualPedalModel(SectionalModel):
    name = "manual_pedal"
    plan_spine = CompositionModel.plan_spine

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer, subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair:
        """Read the same counterpoint frame that a separate four-part fugue can use."""
        pair = subject_source.generate(brief=brief)
        assert pair.source_stem is not None, "the organ toccata needs a committed subject; use ordinary intricacy or pin a subject"
        return pair

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> None:
        """The runs stop before a broad outer-voice cadence."""
        return None

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        assert brief.schedule_bars is None, f"{brief.genre}: the three sections own their lengths; drop --bars"
        return sum(section_lengths(brief))

    def final_cadence_request(self, *, brief: ResolvedBrief, scoring: Scoring) -> FinalCadenceRequest:
        request = super().final_cadence_request(brief=brief, scoring=scoring)
        parts = close_parts(scoring=scoring)
        return replace(request, compasses=tuple(
            (scoring.assignments[part].sounding_low, scoring.assignments[part].sounding_high) for part in parts))

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, scoring: Scoring, arc: DramaturgicArc,
        cadences: list[CadenceSpec], key_journey: list[tuple[int, str]], total_bars: int, content_rng: RngSource,
        tracer: Tracer = NULL_TRACER, register_frame: RegisterFrame | None,
    ) -> PlanSpans:
        assert pair is not None, "the organ toccata needs a library subject to develop"
        spans, grid = plan_manual_pedal(brief=brief, pair=pair, scoring=scoring, cadences=cadences,
                                        key_journey=key_journey, total_bars=total_bars, content_rng=content_rng, tracer=tracer)
        final = cadences[-1]
        tail = spans[-1].chordal
        assert tail is not None, "the manual and pedal plan must seat the close from its final reply"
        targets = {part: tail.last(part) for part in scoring.assignments}
        return PlanSpans(entries=[], episodes=[], figurations=spans, harmonic_grid=grid,
                         cadences=[*cadences[:-1], replace(final, gather_target=targets)])
