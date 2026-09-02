# Duration convention: whole-note units.

"""The `canon_engine` Form (design section 5, Stage 2) -- the general canon engine, a SIBLING
of the shipped `canon` Form through the migration (both compose, so the operator ranks the
engine by ear). One generator is composed by the cell solver so its images are gate-clean;
the derived voices are minted from it. Thin: the engine lives in `canon.canon_engine` and the
solver in `canon.canon_*`.

Stage 2: one generator, delay-only maps, a single key, no free voice, the unified appended
close (built by the base spine, rendered by the driver). Register frame and inferred grid
are later stages; the harmonic grid here is the declared ground (a report grid -- the solver
gates on voice-leading, not chords).
"""

from fractions import Fraction
from pathlib import Path

from composition_model.base import PlanSpans
from composition_model.imitative import ImitativeModel
from common.domain import (
    CadenceSpec, DramaturgicArc, FigurationSpec, FormalPlan, GeneratedSubjectPair, Note, Scoring,
)
from planner.harmonic_planner import plan_harmonic_grid
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

from canon.canon_engine import body_bars_for, draw_engine_pair, solve_pair
from canon.canon_invariant import derivation_breaches
from weave.weave_note import to_notes


class CanonEngineModel(ImitativeModel):
    name = "canon_engine"
    min_voice_overlap_semitones = 0

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        return [tonic]                       # a single key (Stage 2)

    def align_journey(
        self, *, key_journey: list[tuple[int, str]], pair: GeneratedSubjectPair | None,
        voice_count: int, cadences: list[CadenceSpec],
    ) -> list[tuple[int, str]]:
        return key_journey

    def body_bars(self, *, brief) -> int:
        assert brief.canon_spec is not None, "canon_engine genre declares no canon: spec"
        return body_bars_for(brief=brief, spec=brief.canon_spec)

    def generate_pair(
        self, *, brief, tracer: Tracer, subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        assert brief.canon_spec is not None, "canon_engine genre declares no canon: spec"
        bl: Fraction = bar_length(metre=brief.metre)
        return draw_engine_pair(
            brief=brief, subject_source=subject_source, spec=brief.canon_spec,
            body_end=self.body_bars(brief=brief) * bl, bar_length_=bl)

    def build_spans(
        self, *, brief, pair: GeneratedSubjectPair | None, scoring: Scoring,
        arc: DramaturgicArc, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
        total_bars: int, content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        # The body spans up to the first close bar; the appended cadence carries the close's
        # harmony. The figuration reports the declared ground; the engine's lines gate on
        # voice-leading, not on it.
        ground = brief.ground_degrees
        body_span: int = total_bars - (cadences[-1].bars if cadences else 0)
        reps = (body_span + len(ground) - 1) // len(ground)
        figs = [FigurationSpec(
            start_bar=1, bars=body_span, from_key=brief.home_key, lead_voice=0,
            progression=tuple((ground * reps)[:body_span]))]
        grid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figs, tracer=tracer)
        return PlanSpans(entries=[], episodes=[], figurations=figs, harmonic_grid=grid)

    def render_model_body(
        self, *, brief, plan: FormalPlan, pair: GeneratedSubjectPair | None,
        scoring: Scoring, bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        assert brief.canon_spec is not None and pair is not None, "canon_engine needs a spec and pair"
        body_end: Fraction = plan.body_bars * bar_length
        sol = solve_pair(brief=brief, pair=pair, spec=brief.canon_spec,
                         bar_length_=bar_length, body_end=body_end)
        notes = to_notes(list(sol.placed), brief.home_key)
        breaches = derivation_breaches(
            notes=notes, solution=sol, spec=brief.canon_spec, key=brief.home_key,
            bar_length=bar_length, body_end=body_end)
        assert not breaches, (
            f"the engine canon is not strict: {breaches[0].detail} (+{len(breaches) - 1} more); "
            f"the solver minted every voice via canon_image, so a breach is a seam bug")
        tracer.trace_decision(
            f"canon_engine: solved {len(sol.generators['dux'].degrees)}-note generator, "
            f"{sol.nodes} nodes, {len(notes)} body notes")
        return notes
