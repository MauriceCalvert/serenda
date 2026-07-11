"""The gesture_stream composition_model (finding #118, P3).

A 2-voice, through-composed Form driven by a composer's mined gesture GRAMMAR: the
non-imitative sibling of the figuration model. It reuses the figuration span-splitter
and the shared harmonic grid, but its surface is the deployed gesture stream
(DIRECTION shaped as the Bach WTC prelude's single tonic-anchored arc -- late-apex
melody, register-descent bass pedal-gathering, uniform-currency-with-terminal-thinning
density; see docs/Tier3_Design/wtc_prelude_analysis -- + SUCCESSION from the frozen
grammar, gesture_stream_direction.build_gesture_plan) realised by the gesture
figuration family (figuration_gesture). P3 is DIRECTION + SUCCESSION only: no subject
or imitation (generate_pair -> None); that is P4. Through-composed (no reprises,
honouring the no-reprises ruling). Register/arc, grid, cadence and output are all
reused, never reinvented (gesture_stream_method.md S6).
"""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants import _ROOT
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    GestureStreamPlan,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.figuration import _figuration_spans
from composition_model.gesture_stream_direction import build_gesture_plan
from figuration.figuration_gesture import render_gesture
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

def _grammar_path(composer: str) -> str:
    """The mined-grammar YAML for the genre's `gesture_composer:` -- the character knob
    (finding #118) that lets one genre A/B Bach vs Telemann."""
    path: Path = _ROOT / "data" / "gesture_grammar" / f"{composer}.yaml"
    assert path.is_file(), (
        f"gesture grammar not found: {path}. Set the genre YAML `gesture_composer:` to a "
        f"composer with a data/gesture_grammar/*.yaml, or mine it (analysis/gesture_mine.py).")
    return str(path)


class GestureStreamModel(CompositionModel):
    name = "gesture_stream"

    # --- Seam 1: resolve (no subject geometry -- inert, schema-valid defaults) ---

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        return ModelKnobs(
            subject_length_bars=1, inversion_distances=[7] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none", archetype_bias=["scalar"])

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # Through-composed, tonic-framed with a dominant excursion (no subject/answer
        # exposition) -- like the figuration prelude's minimal arc.
        return [tonic, dominant_label, tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    # --- Seam 3a: content (no subject in P3) ---------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2b: sections ---------------------------------------------------

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        figurations: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars)
        plan: GestureStreamPlan = build_gesture_plan(
            grammar_path=_grammar_path(brief.gesture_composer), scoring=scoring,
            total_bars=total_bars, melody_voice=figurations[0].lead_voice)
        figurations = [replace(fg, gesture_stream=plan) for fg in figurations]
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars)
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=figurations, tracer=tracer)
        return PlanSections(
            entries=[], episodes=[], figurations=figurations, harmonic_grid=harmonic_grid)

    # --- Seam 3b: render -----------------------------------------------------

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            gesture_notes: list[Note] = render_gesture(
                spec=fg, scoring=scoring, bar_length=bar_length,
                harmonic_grid=plan.harmonic_grid, tracer=tracer)
            notes.extend(gesture_notes)
            tracer.trace_render_section(spec=fg, notes=gesture_notes, plan=plan)
        return notes
