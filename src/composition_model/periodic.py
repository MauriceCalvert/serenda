"""The periodic composition_model — the dances (binary form, metric gait).

genre_pluralism.md §4: spine = a metric gait, relation = symmetric phrasing
in binary form, time-governor = binary tonal motion I→V ‖ V→I. Genres: the
suite dances (minuet, gigue, bourrée, gavotte, sarabande, allemande,
courante).

This is M2, staged as the prelude (M1) was — one thing at a time
(genre_phases law). **Probe 1 (this) introduces the binary symmetric FORM**:
two equal halves split by a structural medial cadence that tonicises the
dominant, returning to a final tonic PAC. The surface is held constant —
the figuration figure-over-bass texture of the prelude is reused unchanged —
so the only variable under audition is the form. **Probe 2 (deferred)** adds
the metric-gait surface (the melodic dance idiom) once Probe 1's form reads
as a distinct genre. See docs/Tier3_Design/periodic_probe.md.
"""

from fractions import Fraction
from pathlib import Path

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
from figuration.figuration_renderer import render_figuration, span_phrase_count
from planner import arc_planner, cadence_planner
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant
from planner.plan_invariants import validate_periodic_invariants

# A binary dance's two structural cadences both span the full two bars.
_CADENCE_BARS: int = 2


class PeriodicModel(CompositionModel):
    name = "periodic"

    # --- Seam 1: resolve -----------------------------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # Like figuration, the periodic model states no subject; supply inert,
        # schema-valid defaults so the shared ResolvedBrief stays typed.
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
        self,
        *,
        merged: dict,
        mode_key: str,
        tonic: str,
        dominant_label: str,
        answer_interval: int,
        seed: int,
        scope: str,
    ) -> list[str]:
        # The binary tonal motion I → V ‖ V → I. This fills the (otherwise
        # unused on this path) subject_key_path; plan_spine builds the
        # bar-anchored journey itself so the dominant lands at the midpoint.
        return [tonic, dominant_label, tonic]

    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        return None

    # --- Seam 3a: content ----------------------------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: object,
    ) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2a: spine (binary I→V ‖ V→I, the override) ---------------------

    def plan_spine(
        self,
        *,
        brief: ResolvedBrief,
        total_bars: int,
        jitter_rng: object,
        arc: DramaturgicArc,
        scoring: Scoring,
        metre: tuple[int, int],
        templates_path: Path,
        inversion_interval: int,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        home_key: str = brief.home_key
        dom_key: str = dominant(home_key)
        midpoint: int = total_bars // 2

        # The key journey: tonic, tonicise the dominant across the medial
        # cadence (bars midpoint-1, midpoint), then back to tonic for the
        # second half. The dominant region is exactly the medial cadence.
        key_journey: list[tuple[int, str]] = [
            (1, home_key),
            (midpoint - 1, dom_key),
            (midpoint + 1, home_key),
        ]

        cadences: list[CadenceSpec] = [
            self._cadence(
                bar=midpoint, local_key=dom_key, arc=arc, scoring=scoring,
                total_bars=total_bars, metre=metre, templates_path=templates_path,
                inversion_interval=inversion_interval, is_final=False,
            ),
            self._cadence(
                bar=total_bars, local_key=home_key, arc=arc, scoring=scoring,
                total_bars=total_bars, metre=metre, templates_path=templates_path,
                inversion_interval=inversion_interval, is_final=True,
            ),
        ]
        return key_journey, cadences

    def _cadence(
        self,
        *,
        bar: int,
        local_key: str,
        arc: DramaturgicArc,
        scoring: Scoring,
        total_bars: int,
        metre: tuple[int, int],
        templates_path: Path,
        inversion_interval: int,
        is_final: bool,
    ) -> CadenceSpec:
        """A full PAC at *bar* in *local_key*, built exactly as
        cadence_planner does (so the renderer treats it identically)."""
        tension: float = arc_planner.tension_at(arc=arc, bar=bar)
        template_name: str = cadence_planner.template_for(
            cadence_type="PAC", tension=tension, is_final=is_final,
        )
        return CadenceSpec(
            bar=bar,
            cadence_type="PAC",
            local_key=local_key,
            suspension=cadence_planner.suspension_for(
                tension=tension, inversion_interval=inversion_interval,
            ),
            bars=_CADENCE_BARS,
            octaves=cadence_planner._octaves_for(
                template_name=template_name,
                local_key=local_key,
                start_bar=bar - _CADENCE_BARS + 1,
                arc=arc,
                scoring=scoring,
                total_bars=total_bars,
                metre=metre,
                templates_path=templates_path,
            ),
            template=template_name,
        )

    # --- Seam 2b: sections ---------------------------------------------------

    def build_sections(
        self,
        *,
        brief: ResolvedBrief,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        arc: DramaturgicArc,
        cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]],
        total_bars: int,
    ) -> PlanSections:
        # Probe 1 holds the surface constant: the figure-over-bass spans of
        # the prelude fill every non-cadence bar of the binary form.
        figurations: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
        )
        validate_periodic_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
            home_key=brief.home_key, dominant_key=dominant(brief.home_key),
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey,
            cadences=cadences,
            entries=[],
            episodes=[],
            total_bars=total_bars,
            metre=brief.metre,
            figurations=figurations,
        )
        return PlanSections(
            entries=[],
            episodes=[],
            figurations=figurations,
            harmonic_grid=harmonic_grid,
        )

    # --- Seam 3b: render -----------------------------------------------------

    def render_body(
        self,
        *,
        brief: ResolvedBrief,
        plan: FormalPlan,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        bar_length: Fraction,
        tracer: object,
    ) -> list[Note]:
        # Surface held constant for Probe 1: figure over bass (Probe 2 will
        # swap this for the metric-gait surface).
        notes: list[Note] = []
        pattern_cursor: int = 0
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            figuration_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=brief.figure_family, pattern_start=pattern_cursor,
            )
            pattern_cursor += span_phrase_count(bars=fg.bars)
            notes.extend(figuration_notes)
            tracer.trace_render_section(spec=fg, notes=figuration_notes, plan=plan)
        return notes

    # --- Seam 3c: performance (A004) -----------------------------------------

    def reprise_bars(self, *, plan: FormalPlan) -> list[tuple[int, int]]:
        # The binary dance is performed ‖: A :‖: B :‖ — each symmetric half
        # sounded twice. The repeat is what makes the binary form audible by
        # ear (it was the missing fairness ingredient in the first Probe-1
        # render, where an identical figuration surface masked the form).
        midpoint: int = plan.total_bars // 2
        return [(1, midpoint), (midpoint + 1, plan.total_bars)]
