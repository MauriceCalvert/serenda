"""The ritornello composition_model -- the Bach concerto-allegro (the 6th Form).

Spine = a recurring thematic frame (the five-limbed ritornello) alternating
with travelling solo episodes; da-capo A B A-prime architecture with the
third-relation splice; the mediant-minor far point; interior landings elided
(only the final close is the engine's hard cadence). Design:
docs/Tier3_Design/bwv1054_genre.md; verified grammar: bwv1054_grammar.md.

The model is stateless: plan_spine, build_spans and render_body each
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
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from planner import arc_planner, cadence_planner
from planner.key_planner import dominant, relative
from planner.plan_invariants import validate_figuration_invariants
from grammar.figures.ritornello.grid_builder import build_grid
from grammar.key_resolver import mediant_minor
from grammar.figures.ritornello.plan_builder import bar_degree_progression, plan_movement
from grammar.plan_types import Segment
from grammar.figures.ritornello.ritornello_plan import RitornelloPlan
import grammar.figures.ritornello.figure_registry  # noqa: F401 (side effect: registers the ritornello figures into the engine)
from grammar.render_dispatch import render_segment
from grammar.replay import shifted, truncated_at
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The ritornello closes at full tilt on the grand descent (bwv1054_grammar.md S6,
# finding #0148): the concerto tutti demands the broad 3-bar `cadenza_grande`
# (6-5-4-3-2-1 over a grounded bass), NOT the seed-drawn thin 2-bar turn -- the
# final gesture is fixed grammar (genre design S8), so the model PINS it rather
# than letting the seeded realisation draw a light close. The 3-bar span also
# lands the da-capo truncation on a clean Epilog cell seam (render_body), so the
# replay drops whole trailing cells instead of orphaning the P-cell octave-drop.
_FINAL_CLOSE_TEMPLATE: str = "cadenza_grande"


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

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """The composed program's own total: `2 * a + b`, each part a sum of
        `spec_bars` over composed segment skeletons. Derived from the seed alone,
        so the sum exists before any span is laid out (S4.2 case (a): a move).

        `requested` is the length-targeted walk request, now carried on the brief
        as `schedule_bars` and narrowed to the BODY's share (S4.4)."""
        return plan_movement(seed=brief.seed, home_key=brief.home_key,
                             requested=brief.schedule_bars).total_bars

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
            force_template=_FINAL_CLOSE_TEMPLATE,
        )
        return key_journey, [final]

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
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
        return PlanSpans(entries=[], episodes=[], figurations=figurations,
                            harmonic_grid=grid)

    def render_model_body(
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
        shift: Fraction = (movement.dacapo_start_bar - 1) * bar_length
        boundary: Fraction = _truncation_seam(
            movement=movement, final=final, bar_length=bar_length, shift=shift,
        )
        for seg in movement.a_segments:
            replayed: list[Note] = shifted(
                render_segment(seg=seg, grid=plan.harmonic_grid),
                shift_whole_notes=shift,
            )
            notes.extend(truncated_at(replayed, boundary=boundary))
        return notes


def _truncation_seam(
    *, movement: RitornelloPlan, final: CadenceSpec, bar_length: Fraction,
    shift: Fraction,
) -> Fraction:
    """The da-capo truncation boundary: the start of the engine's final close,
    which the replay hands its trailing bars to (bwv1054_genre.md S6).

    Asserted to be a LIMB SEAM (finding #0148): it falls on a whole bar (every
    Epilog cell is bar-long, so a bar seam is a cell seam) and no earlier than
    the last ritornello's (R5's) replayed start -- so the close replaces only
    R5's trailing Epilog cells, never clipping into an earlier segment's figure.
    `truncated_at` then drops those whole cells rather than clipping note-tails."""
    boundary: Fraction = (final.bar - final.bars) * bar_length
    assert boundary % bar_length == 0, (
        f"final-close boundary {boundary} is not on a bar/limb seam "
        f"(bar_length {bar_length}); a mid-cell cut orphans the Epilog (#0148)"
    )
    last_a: Segment = movement.a_segments[-1]
    r5_replay_start: Fraction = (last_a.start_bar - 1) * bar_length + shift
    assert boundary >= r5_replay_start, (
        f"final close starts at bar-offset {boundary} but R5's replay starts at "
        f"{r5_replay_start}: a {final.bars}-bar close would truncate an earlier "
        f"segment, not just R5's trailing Epilog cells (#0148)"
    )
    return boundary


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
