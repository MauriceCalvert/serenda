"""The ritornello composition_model -- the Bach concerto-allegro (the 6th Form).

Spine = a recurring thematic frame (the five-limbed ritornello) alternating
with travelling solo episodes; da-capo A B A-prime architecture with the
third-relation splice; the mediant-minor far point; interior landings elided
(only the final close is the engine's hard cadence). Design:
docs/Tier3_Design/bwv1054_genre.md; verified grammar: bwv1054_grammar.md.

The model is stateless: plan_spine, build_sections and render_body each
reproduce the identical RitornelloPlan from (seed, home_key, total_bars)
via plan_builder (A005 -- all draws are salted planner streams).
"""

from fractions import Fraction
from pathlib import Path

from cadence.cadence_policy import CadencePolicy, load_policy
from common.constants import CADENCE_POLICY_PATH, CADENCE_SLOT_FINAL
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
from planner import arc_planner, cadence_planner
from planner.key_planner import dominant, relative
from planner.plan_invariants import validate_figuration_invariants
from grammar.verbs.ritornello.grid_builder import build_grid
from grammar.key_resolver import mediant_minor
from grammar.verbs.ritornello.plan_builder import bar_degree_progression, plan_movement
from grammar.plan_types import Segment
from grammar.verbs.ritornello.plan import RitornelloPlan
import grammar.verbs.ritornello.verb_registry  # noqa: F401 (side effect: registers the ritornello verbs into the engine)
from grammar.render_dispatch import render_segment
from grammar.replay import shifted, truncated_at
from rng import RngSource
from tracer import NULL_TRACER, Tracer


class RitornelloModel(CompositionModel):
    name = "ritornello"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        return ModelKnobs(
            subject_length_bars=1,
            inversion_distances=[7] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none",
            archetype_bias=["scalar"],
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        assert mode_key == "major", (
            f"the ritornello Form supports MAJOR home keys only (v1); got a "
            f"minor key. The verified minor-mode concerto schema differs "
            f"structurally -- see docs/Tier3_Design/bwv1054_genre.md S1."
        )
        return [tonic, dominant_label, tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        return None

    def resolve_total_bars(
        self, *, brief: ResolvedBrief, requested: int | None,
    ) -> int | None:
        return plan_movement(seed=brief.seed, home_key=brief.home_key,
                             requested=requested).total_bars

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        plan: RitornelloPlan = plan_movement(
            seed=brief.seed, home_key=brief.home_key, requested=total_bars,
        )
        key_journey: list[tuple[int, str]] = _key_journey(plan=plan)
        policy: CadencePolicy = load_policy(CADENCE_POLICY_PATH)
        final: CadenceSpec = cadence_planner.build_cadence_spec(
            bar=total_bars, slot=CADENCE_SLOT_FINAL, local_key=brief.home_key,
            tension=arc_planner.tension_at(arc=arc, bar=total_bars), arc=arc,
            scoring=scoring, total_bars=total_bars, metre=metre,
            templates_path=templates_path, policy=policy,
            inversion_interval=inversion_interval, cadence_rng=cadence_rng,
        )
        return key_journey, [final]

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        plan: RitornelloPlan = plan_movement(
            seed=brief.seed, home_key=brief.home_key, requested=total_bars,
            idiom=brief.idiom,
        )
        final: CadenceSpec = cadences[-1]
        figurations: list[FigurationSpec] = _mirror_spans(
            plan=plan, cadence_bars=final.bars,
        )
        validate_figuration_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
        )
        grid: HarmonicGrid = build_grid(plan=plan, final_cadence=final)
        return PlanSections(entries=[], episodes=[], figurations=figurations,
                            harmonic_grid=grid)

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        movement: RitornelloPlan = plan_movement(
            seed=brief.seed, home_key=brief.home_key, requested=plan.total_bars,
            idiom=brief.idiom,
        )
        notes: list[Note] = []
        for seg in movement.a_segments + movement.b_segments:
            notes.extend(render_segment(seg=seg, grid=plan.harmonic_grid))
        final: CadenceSpec = plan.cadences[-1]
        boundary: Fraction = (final.bar - final.bars) * bar_length
        shift: Fraction = (movement.dacapo_start_bar - 1) * bar_length
        for seg in movement.a_segments:
            replayed: list[Note] = shifted(
                render_segment(seg=seg, grid=plan.harmonic_grid),
                shift_whole_notes=shift,
            )
            notes.extend(truncated_at(replayed, boundary=boundary))
        return notes


def _key_journey(plan: RitornelloPlan) -> list[tuple[int, str]]:
    journey: list[tuple[int, str]] = []
    shift: int = plan.dacapo_start_bar - 1
    stations: list[tuple[int, str]] = [
        (seg.start_bar, seg.local_key)
        for seg in plan.a_segments + plan.b_segments
    ] + [(seg.start_bar + shift, seg.local_key) for seg in plan.a_segments]
    for bar, key in stations:
        if journey and journey[-1][1] == key:
            continue
        journey.append((bar, key))
    return journey


def _mirror_spans(plan: RitornelloPlan, cadence_bars: int) -> list[FigurationSpec]:
    def span(seg: Segment, shift: int, bars: int) -> FigurationSpec:
        return FigurationSpec(
            start_bar=seg.start_bar + shift, bars=bars, from_key=seg.local_key,
            lead_voice=0, progression=bar_degree_progression(seg)[:bars],
        )

    out: list[FigurationSpec] = [
        span(seg, 0, seg.bars) for seg in plan.a_segments + plan.b_segments
    ]
    shift: int = plan.dacapo_start_bar - 1
    body_end: int = plan.total_bars - cadence_bars   # last body-owned bar
    for seg in plan.a_segments:
        start: int = seg.start_bar + shift
        bars: int = min(seg.bars, body_end - start + 1)
        if bars <= 0:
            continue
        out.append(span(seg, shift, bars))
    return out
