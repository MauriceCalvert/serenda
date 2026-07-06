"""The sectional composition_model -- block contrast & return (genre_taxonomy.md
Phase 4, the last Form).

A sectional piece is a sequence of typed blocks that CONTRAST and RETURN: a
toccata's running passaggi against chordal flourishes, an overture's dotted-chordal
frame, a fantasia's shifting textures. This is the Form that carries **per-section
idiom** (genre_taxonomy.md S3/S6, the operator's "fortspinnung pops up in a
fantasia" case one texture down): each section renders in its OWN figure family,
where the whole-piece idioms of Phases 1-3 are the one-section degenerate case.

It reuses the figuration spine and span-splitter wholesale (A007) -- the sections
ARE figuration spans split at the key-journey boundaries -- and only diverges in
assigning each span a per-section figure family (FigurationSpec.figure_family) from
a contrast palette: the resolved (running) idiom's family alternating with a
contrasting family, so the texture blocks alternate R-C-R-C and return. The running
family is the resolved idiom; the contrast is chordal (or scalar when the running
family is itself chordal). Determinism (A005): the palette is a fixed alternation,
no RNG.
"""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants import IDIOM_FIGURE_FAMILY
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.figuration import _figuration_spans
from figuration.figuration_renderer import render_figuration
from planner import key_journey_resolver
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The idiom -> figure-family map the sectional model draws its section textures
# from: the four figure idioms plus chordal (the homophonic contrast block). An
# idiom outside this set (fortspinnung via the tower, pedal) is not yet a sectional
# section texture -- a hard, named error, no silent fallback.
_SECTION_FAMILY: dict[str, str] = {**IDIOM_FIGURE_FAMILY, "chordal": "chordal"}


def _section_families(running_idiom: str | None) -> tuple[str, str]:
    """(running, contrast) figure families for the section palette. The running
    family is the resolved idiom's; the contrast is chordal, or scalar when the
    running family is itself chordal (so the two blocks always differ)."""
    running: str | None = _SECTION_FAMILY.get(running_idiom) if running_idiom else None
    assert running is not None, (
        f"idiom {running_idiom!r} has no sectional section texture. Sectional "
        f"section idioms: {sorted(_SECTION_FAMILY)} (fortspinnung/pedal are not yet "
        f"sectional textures -- genre_taxonomy.md Phase 4 debt)."
    )
    contrast: str = "chordal" if running != "chordal" else "scalar"
    return running, contrast


class SectionalModel(CompositionModel):
    name = "sectional"

    # --- Seam 1: resolve (no subject, like figuration) -----------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        return ModelKnobs(
            subject_length_bars=1,
            inversion_distances=[7] * (voice_count - 1),
            stretto="none",
            opening_degree=1,
            codetta="none",
            archetype_bias=["scalar"],
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # A sectional piece travels the same tonic-framed development route as a
        # figuration piece (the sections sound in the local keys the journey pins).
        dev_journey: list[str] = merged.get(
            f"development_journey_{mode_key}", [dominant_label],
        )
        dev_journey = key_journey_resolver.truncate_journey(journey=dev_journey, scope=scope)
        return [tonic] + dev_journey + [tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    # --- Seam 3a: content (no subject) ---------------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2b: sections (per-section idiom) -------------------------------

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        running, contrast = _section_families(brief.idiom)
        palette: tuple[str, str] = (running, contrast)
        base_spans: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
            figure_trading=False,
        )
        # Alternate the two block textures across sections (contrast & return).
        spans: list[FigurationSpec] = [
            replace(sp, figure_family=palette[i % 2])
            for i, sp in enumerate(base_spans)
        ]
        validate_figuration_invariants(
            figurations=spans, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=spans,
            tracer=tracer,
        )
        return PlanSections(
            entries=[], episodes=[], figurations=spans, harmonic_grid=harmonic_grid,
        )

    # --- Seam 3b: render (each section in its own family) ---------------------

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            section_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=family, tracer=tracer,
            )
            notes.extend(section_notes)
            tracer.trace_render_section(spec=fg, notes=section_notes, plan=plan)
        return notes
