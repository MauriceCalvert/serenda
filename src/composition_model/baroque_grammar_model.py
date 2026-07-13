"""BaroqueGrammarModel -- the unified data-driven baroque grammar as a Form (step 9).

One composition_model that hosts the grammar-inheritance tree
(src/baroque_grammar). build_sections resolves a grammar leaf, draws the mined
cell, and deploys the verb bodies into FigurationSpec spans; render_body reuses
the shared figuration renderer verbatim (A007) -- so a resolved
prelude.through_composed leaf reproduces the shipped spun_gesture prelude (doc
SS10). The leaf is chosen by mode for now (Major/Minor ThroughComposed); the
RoundedBinary line + a genre-YAML grammar-node selector are the next increment.
The subject-less seam methods are inert (mirroring PreludeArchModel).
"""
from fractions import Fraction
from pathlib import Path

from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FormalPlan,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
)

from baroque_grammar.prelude_ids import TC_MAJOR, TC_MINOR
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.grammar_deploy.deploy_sections import deploy_sections
from figuration.figuration_renderer import render_figuration
from rng import RngSource
from tracer import NULL_TRACER, Tracer


class BaroqueGrammarModel(CompositionModel):
    name = "baroque_grammar"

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
        return [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        return None

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: RngSource, tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        leaf: str = TC_MINOR if brief.mode == "minor" else TC_MAJOR
        return deploy_sections(
            leaf_id=leaf, home_key=brief.home_key, seed=brief.seed, metre=brief.metre,
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
            content_rng=content_rng, tracer=tracer)

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            phase_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length, metre=brief.metre,
                harmonic_grid=plan.harmonic_grid, figure_family=family, tracer=tracer)
            notes.extend(phase_notes)
            tracer.trace_render_section(spec=fg, notes=phase_notes, plan=plan)
        return notes
