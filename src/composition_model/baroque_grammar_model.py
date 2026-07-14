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

from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.grammar_deploy.deploy_sections import deploy_sections
from figuration.figuration_renderer import render_figuration
from rng import RngSource
from tracer import NULL_TRACER, Tracer


class BaroqueGrammarModel(CompositionModel):
    name = "baroque_grammar"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # A real subject: the invariant spun cell comes from the subject generator
        # (LAW 2026-07-13). subject_length_bars=2 so the kopfmotiv zone has room. The
        # archetype is TRIADIC (arpeggic): the spun figure snaps its notes to CHORD
        # TONES, so a chord-tone (broken-chord) cell spins cleanly, whereas a scalar
        # cell collapses adjacent steps onto the same chord tone (a stutter).
        return ModelKnobs(
            subject_length_bars=2, inversion_distances=[7] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none", archetype_bias=["triadic"])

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
        # The genre YAML addresses the abstract leaf-family (brief.grammar_node);
        # the mode picks the Major/Minor leaf (doc SS10). key_journey is rebuilt
        # inside deploy_sections from the sized phases (the modulating grid).
        suffix: str = "minor" if brief.mode == "minor" else "major"
        return deploy_sections(
            brief=brief, leaf_id=f"{brief.grammar_node}.{suffix}", cadences=cadences,
            total_bars=total_bars, content_rng=content_rng, tracer=tracer)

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
