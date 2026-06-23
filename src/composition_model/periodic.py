"""The periodic composition_model — the dances (binary form, metric gait).

genre_pluralism.md §4: spine = a metric gait, relation = symmetric phrasing
in binary form, time-governor = binary tonal motion I→V ‖ V→I. Genres: the
suite dances (minuet, gigue, bourrée, gavotte, sarabande, allemande,
courante).

This is M2, staged as the prelude (M1) was — one thing at a time
(genre_phases law). **Probe 1 introduced the binary symmetric FORM** (two
equal halves split by a medial dominant cadence, returning to a final tonic
PAC) and was ruled by ear: the form alone does not read as a distinct genre.
**Probe 2 builds the GAIT** — the dance's identity proper: triple metre and a
phrased melody-over-accompaniment surface (gait_renderer), in place of the
figure-over-bass. That is what turns the binary form into a minuet. See
docs/Tier3_Design/periodic_probe.md.
"""

import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    FormalPlan,
    GaitVariant,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from cadence.cadence_policy import CadencePolicy, load_policy
from common.constants import (
    CADENCE_POLICY_PATH,
    CADENCE_SLOT_DOUBLE_BAR,
    CADENCE_SLOT_FINAL,
    GAIT_PEAK_FRACTION_CHOICES,
    GAIT_PEAK_STEPS_CHOICES,
    GAIT_PROGRESSION_CYCLES,
    GAIT_VARIANT_RANK_SPACE,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.figuration import _figuration_spans
from figuration.gait_renderer import render_gait
from planner import arc_planner, cadence_planner
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant
from planner.plan_invariants import validate_periodic_invariants
from planner.progression_planner import plan_figuration_progression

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
        cadence_rng: "random.Random",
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

        # The two structural cadences run through the canonical policy
        # (finding #0071): the medial is the binary DOUBLE-BAR slot (IAC or
        # PAC by the seeded draw, with period tells), the close is the FINAL
        # slot (PAC). Both are 2-bar full cadences in this form.
        policy: CadencePolicy = load_policy(CADENCE_POLICY_PATH)
        cadences: list[CadenceSpec] = [
            cadence_planner.build_cadence_spec(
                bar=midpoint, slot=CADENCE_SLOT_DOUBLE_BAR, local_key=dom_key,
                tension=arc_planner.tension_at(arc=arc, bar=midpoint),
                arc=arc, scoring=scoring, total_bars=total_bars, metre=metre,
                templates_path=templates_path, policy=policy,
                inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            ),
            cadence_planner.build_cadence_spec(
                bar=total_bars, slot=CADENCE_SLOT_FINAL, local_key=home_key,
                tension=arc_planner.tension_at(arc=arc, bar=total_bars),
                arc=arc, scoring=scoring, total_bars=total_bars, metre=metre,
                templates_path=templates_path, policy=policy,
                inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            ),
        ]
        assert all(c.bars == _CADENCE_BARS for c in cadences), (
            "the binary dance expects 2-bar cadences; the DOUBLE-BAR/FINAL "
            "slots must emit only full cadences"
        )
        return key_journey, cadences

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
        content_rng: "random.Random",
    ) -> PlanSections:
        # The binary spine's spans, then the per-piece seed-driven variety
        # (A005, planner-drawn, replayed deterministically). Two independent
        # axes, both stamped on EVERY span (a minuet keeps one identity):
        #   - HARMONY: one root-degree progression cycle from the repertoire, so
        #     two minuets in the same key differ in their phrase harmony, not
        #     only the surface (the operator's "same harmonic model" verdict).
        #   - MELODY: one GaitVariant (motif/cadence-cell rank, arch peak), so
        #     the tune's rhythm and contour vary. The renderer maps each rank
        #     onto whatever legal candidates exist — there is no illegal draw.
        figurations: list[FigurationSpec] = _figuration_spans(
            cadences=cadences, key_journey=key_journey, total_bars=total_bars,
        )
        cycle: tuple[int, ...] = content_rng.choice(GAIT_PROGRESSION_CYCLES)
        variant: GaitVariant = GaitVariant(
            motif_rank=content_rng.randrange(GAIT_VARIANT_RANK_SPACE),
            secondary_rank=content_rng.randrange(GAIT_VARIANT_RANK_SPACE),
            rhythm_plan_rank=content_rng.randrange(GAIT_VARIANT_RANK_SPACE),
            cadence_rank=content_rng.randrange(GAIT_VARIANT_RANK_SPACE),
            peak_fraction=content_rng.choice(GAIT_PEAK_FRACTION_CHOICES),
            peak_steps=content_rng.choice(GAIT_PEAK_STEPS_CHOICES),
        )
        figurations = [
            replace(
                fg,
                gait_variant=variant,
                progression=plan_figuration_progression(
                    span_bars=fg.bars, cycle=cycle,
                ),
            )
            for fg in figurations
        ]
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
        # Probe 2: the metric-gait surface — a phrased melody over a light
        # bass (gait_renderer), filling each non-cadence span. This is the
        # dance's identity; the spans are the same figuration spans (covering
        # every non-cadence bar), now realised as a tune, not a figure.
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            gait_notes: list[Note] = render_gait(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
            )
            notes.extend(gait_notes)
            tracer.trace_render_section(spec=fg, notes=gait_notes, plan=plan)
        return notes

    # --- Seam 3c: performance (A004) -----------------------------------------

    def reprise_bars(self, *, plan: FormalPlan) -> list[tuple[int, int]]:
        # The binary dance is performed ‖: A :‖: B :‖ — each symmetric half
        # sounded twice. The repeat is what makes the binary form audible by
        # ear (it was the missing fairness ingredient in the first Probe-1
        # render, where an identical figuration surface masked the form).
        midpoint: int = plan.total_bars // 2
        return [(1, midpoint), (midpoint + 1, plan.total_bars)]
