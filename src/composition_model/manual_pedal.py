"""Manual passagework, pedal entry and chordal answers for one organist."""

from dataclasses import replace
from pathlib import Path

from common.close_order import close_parts
from common.domain import CadenceSpec, DramaturgicArc, GeneratedSubjectPair, ResolvedBrief, Scoring
from common.domain_register import RegisterFrame
from composition_model.base import CompositionModel, PlanSpans
from composition_model.manual_pedal_form import MANUAL_PEDAL_METRE, body_key_journey, section_lengths
from composition_model.manual_pedal_plan import plan_manual_pedal
from composition_model.sectional import SectionalModel
from composition_model.manual_prize_rules import prize_final_motion, prize_subject_fits, prize_work
from planner.cadence_final_draw import FinalCadenceRequest
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from subject_draw_exhaustion import SubjectPoolExhausted
from tracer import NULL_TRACER, Tracer


class ManualPedalModel(SectionalModel):
    name = "manual_pedal"

    def pinned_metre(self, *, merged: dict, seed: int, mode: str) -> tuple[int, int]:
        """The manual and pedal plans use one whole-note bar per authored section event."""
        return MANUAL_PEDAL_METRE

    def plan_spine(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None, body_bars: int,
        jitter_rng: RngSource | None, arc: DramaturgicArc, scoring: Scoring, metre: tuple[int, int],
        templates_path: Path, inversion_interval: int, cadence_rng: RngSource,
        tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        _, cadences = CompositionModel.plan_spine(
            self, brief=brief, pair=pair, body_bars=body_bars, jitter_rng=jitter_rng,
            arc=arc, scoring=scoring, metre=metre, templates_path=templates_path,
            inversion_interval=inversion_interval, cadence_rng=cadence_rng, tracer=tracer)
        return body_key_journey(brief), cadences

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer, subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair:
        """Read the same counterpoint frame that a separate four-part fugue can use."""
        pair = subject_source.generate(brief=brief)
        assert pair.source_stem is not None, "the organ toccata needs a committed subject; use ordinary intricacy or pin a subject"
        return _prize_pair(brief=brief, first=pair, source=subject_source) if prize_work(brief) else pair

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
        return replace(request, running_subdivision=prize_final_motion(brief) or request.running_subdivision,
                       compasses=tuple((scoring.assignments[part].sounding_low, scoring.assignments[part].sounding_high)
                                       for part in parts))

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


def _prize_pair(*, brief: ResolvedBrief, first: GeneratedSubjectPair, source: SubjectSource) -> GeneratedSubjectPair:
    """Use the first seed-ranked subject certified for every block of Prize Work."""
    if prize_subject_fits(brief=brief, pair=first):
        return first
    assert not brief.subject_stem, f"{brief.subject_stem} is missing certificates required by Prize Work."
    offset = brief.draw_offset + 1
    while True:
        try:  # lawcheck: L001 the committed pool is finite and signals exhaustion at its end
            pair = source.generate(brief=replace(brief, draw_offset=offset))
        except SubjectPoolExhausted:
            break
        if prize_subject_fits(brief=brief, pair=pair):
            return pair
        offset += 1
    assert False, f"No committed {brief.mode} subject is certified for this Prize Work route in {brief.home_key}."
