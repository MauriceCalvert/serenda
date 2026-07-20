"""The sectional composition_model -- block contrast & return (genre_taxonomy.md
Phase 4, the last Form).

A sectional piece is a sequence of typed blocks that CONTRAST and RETURN: a
toccata's running passaggi against chordal flourishes, an overture's dotted-chordal
frame, a fantasia's shifting textures. This is the Form that carries **per-section
idiom** (genre_taxonomy.md S3/S6, the operator's "fortspinnung pops up in a
fantasia" case one texture down): each section renders in its OWN figure family,
where the whole-piece idioms of Phases 1-3 are the one-section degenerate case.

It reuses the figuration spine and span-splitter wholesale (A007) -- the sections
ARE figuration spans split at the key-journey boundaries -- and diverges in
assigning each span a per-section figure family (FigurationSpec.figure_family) from
a contrast palette: the resolved (running) idiom's family framing (first + last
section) a seed-drawn layout of running/contrast interior blocks, so the texture
blocks contrast and RETURN. The running family is the resolved idiom; the contrast
is chordal (or scalar when the running family is itself chordal).

Seed variety (seed_must_vary_everything, operator 2026-07-20): build_sections draws
its harmony cycle, figure shape, register contour (the shared figuration draw) and
the section-family layout off content_rng (A005: RNG in the planner, the renderer
stays deterministic), so two seeds of the same sectional genre recompose the whole
body -- not only the cadence.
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
from planner.cadence_planner import plan_cadences
from planner.figuration_variety import FigurationVariety, draw_figuration_variety
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# Da-capo ternary section fractions (grammar S9.7): section A runs [0, A), the
# contrasting middle B runs [A, A2), the reprise A' runs [A2, end). Two toccata
# frames (~40% each) flank a shorter middle (~20%), the running texture returning
# home at ~0.6 -- the observed Telemann head-return band is frac 0.56-0.77.
_DACAPO_A_FRACTION: float = 0.4
_DACAPO_A2_FRACTION: float = 0.6

# The idiom -> figure-family map the sectional model draws its section textures
# from: a CURATED SUBSET of IDIOM_FIGURE_FAMILY -- the figure idioms whose family is
# a self-contained per-section texture, plus chordal (the homophonic contrast
# block). Deliberately decoupled from IDIOM_FIGURE_FAMILY's full membership: adding
# a figuration idiom (e.g. pedal, a WHOLE-PIECE drone, not a section texture) does
# NOT silently become a sectional section. An idiom outside this set (fortspinnung
# via the tower, pedal) is not yet a sectional section texture -- a hard, named
# error, no silent fallback.
_SECTION_IDIOMS: frozenset[str] = frozenset(
    {"broken_chord", "chromatic", "walking_bass", "scalar", "bariolage", "chordal"})
_SECTION_FAMILY: dict[str, str] = {
    idiom: IDIOM_FIGURE_FAMILY[idiom] for idiom in _SECTION_IDIOMS
}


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


def _assign_section_families(
    *, n_sections: int, running: str, contrast: str, content_rng: RngSource,
) -> list[str]:
    """Seed-drawn per-section family layout (seed_must_vary_everything, operator
    2026-07-20), replacing the blind R-C-R-C parity alternation. The FRAME is fixed
    -- the first and last section carry the RUNNING family, so the identity texture
    opens the piece and RETURNS to close it (a real contrast-and-return, not a
    parity coincidence) -- while each INTERIOR section is drawn running-or-contrast
    off content_rng (A005). A piece with an interior always shows at least one
    contrast block, so two seeds lay out their textures differently yet every
    sectional piece still frames and returns."""
    if n_sections <= 1:
        return [running] * n_sections
    families: list[str] = []
    for i in range(n_sections):
        if i in (0, n_sections - 1):
            families.append(running)          # frame + return
        else:
            families.append(content_rng.choice((running, contrast)))
    if n_sections >= 3 and contrast not in families:
        families[n_sections // 2] = contrast  # guarantee a real contrast block
    return families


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

    # --- Seam 2a: spine (da-capo ternary override) ---------------------------

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        # Default sectional spine (block contrast, budgeted cadences) unless the genre
        # asks for a da capo; then hand-build home | excursion | home so two toccata
        # frames flank a shorter middle and the texture returns home (grammar S9.7).
        if not brief.da_capo:
            return super().plan_spine(
                brief=brief, total_bars=total_bars, jitter_rng=jitter_rng, arc=arc,
                scoring=scoring, metre=metre, templates_path=templates_path,
                inversion_interval=inversion_interval, cadence_rng=cadence_rng,
                tracer=tracer,
            )
        home: str = brief.home_key
        path: list[str] = brief.subject_key_path
        excursion: str = path[1] if len(path) > 1 and path[1] != home else dominant(home)
        mid1: int = max(2, round(total_bars * _DACAPO_A_FRACTION))
        mid2: int = max(mid1 + 1, round(total_bars * _DACAPO_A2_FRACTION))
        key_journey: list[tuple[int, str]] = [(1, home), (mid1, excursion), (mid2, home)]
        cadences: list[CadenceSpec] = plan_cadences(
            key_journey=key_journey, arc=arc, total_bars=total_bars, metre=metre,
            scoring=scoring, templates_path=templates_path,
            inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            continuous=brief.continuous_flow, tracer=tracer,
        )
        return key_journey, cadences

    # --- Seam 2b: sections (per-section idiom) -------------------------------

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        # The per-piece seed-drawn variety (seed_must_vary_everything, operator
        # 2026-07-20): a harmony cycle, a figure-shape variant and a register
        # contour (the shared figuration draw, A007), PLUS a seed-drawn section-
        # family layout -- so two seeds of a toccata/fantasia differ in harmony,
        # texture layout, figure shape AND contour, not just the cadence.
        running, contrast = _section_families(brief.idiom)
        variety: FigurationVariety = draw_figuration_variety(
            content_rng=content_rng, scoring=scoring, lead_voice=0,
            total_bars=total_bars,
        )
        base_spans: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
            figure_trading=False, cycle=variety.cycle,
        )
        families: list[str] = _assign_section_families(
            n_sections=len(base_spans), running=running, contrast=contrast,
            content_rng=content_rng,
        )
        # Stamp each section its family and the seed figure shape. The register
        # CONTOUR is deliberately NOT applied here: a sectional piece mixes a running
        # family (which would follow the per-bar base-octave contour) with fixed-
        # register chordal blocks, so a contour seat on one side of a section seam and
        # a fixed seat on the other produces a register discontinuity the physical-leap
        # guard rightly rejects. Sectional variety is carried by the harmony cycle, the
        # seed-drawn section-family layout and the figure shape -- three independent
        # per-seed levers -- without the seam-leaping contour.
        spans: list[FigurationSpec] = [
            replace(sp, figure_family=fam, figure_variant=variety.figure_variant)
            for sp, fam in zip(base_spans, families)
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
