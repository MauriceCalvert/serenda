"""The fortspinnung composition_model -- the full-length prelude behind the
registry (prelude_refactor_plan.md item 1a.1, finding 0124).

Routes the self-contained fortspinnung tower (figuration/fortspinnung/) through
``compose()``, so the prelude gains the shared pipeline's dynamics, engraving and
humanisation it lacked, and opens the Note-stream + modulating-grid slots the
Phase-2 content (structural bass, applied dominants) writes into. PLAN-FIRST
(genre_taxonomy.md S7): the planning seams (resolve_total_bars, plan_spine,
build_spans, journey_labels) call the cheap ``plan_tower`` and read the length,
key journey and modulating grid off the plan. This model NO LONGER RENDERS (#0152
convergence): its body is ONE continuous FigurationSpec, rendered by the SHARED
FigurationModel.render_body via ``render_continuous_span`` (the tower events over
the plan's modulating grid), so the two figuration idioms share one render path.
Planning still precedes rendering (A008) and the plan is the single source both the
grid and the notes derive from -- the tower is composed once per piece, not
reverse-engineered from a finished render. The single PAC is the tower's own close
(in those rendered events), so plan_spine returns zero SHARED cadences -- legal
because build_spans runs the fortspinnung coverage invariant, not the figuration
one (which requires a shared final PAC). The
emergent tour length is reconciled with the bar-centric planner by SELF-SIZING:
resolve_total_bars returns the tour's own bar count (ignoring any requested
total_bars), read off the plan, which the driver feeds the planner before it plans,
so the frame always matches the tour from every entry point.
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
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.fortspinnung_grid import build_grid
from composition_model.fortspinnung_plan import (
    TowerPlan,
    emergent_total_bars,
    plan_tower,
)
from composition_model.fortspinnung_spans import (
    figurations,
    key_journey,
    validate_fortspinnung_invariants,
)
from rng import RngSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer


class FortspinnungModel(CompositionModel):
    name = "fortspinnung"

    # --- Seam 1: resolve -----------------------------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # No subject: inert, schema-valid defaults (no knob is read on this path).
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
        # Inert for this model: plan_spine owns the real (modulating) journey the
        # tour travels; this tonic-framed placeholder keeps subject_key_path typed.
        return [tonic, dominant_label, tonic]

    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        return None

    # --- Seam 2 (pre): length (self-size, ignore total_bars) -----------------

    def body_bars(self, *, brief: ResolvedBrief) -> int:
        """Fortspinnung self-sizes: its length is the spun tour's, and nothing
        else's. Every entry point -- the generic compose.py, the publisher,
        compose_fortspinnung -- frames the tour's TRUE length, never a drawn or
        passed value that would pad an empty tail (operator ruling 2026-07-06:
        fortspinnung has a natural N bars and ignores total_bars).

        S4.2 case (a): a move, not an authoring. `emergent_total_bars` is a pure
        derivation off the plan, already the single source every fortspinnung
        seam reads. This model is reached for `--genre fortspinnung` through
        `FigurationModel.length_authority` (S4.2a), which is what keeps the
        2026-07-06 ruling true by construction rather than by exception."""
        return emergent_total_bars(brief)

    # --- Seam 3a: content ----------------------------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2a: spine (modulating tour, no SHARED cadence) -----------------

    def plan_spine(
        self, *, brief: ResolvedBrief, total_bars: int,
        jitter_rng: "RngSource | None", arc: DramaturgicArc, scoring: Scoring,
        metre: tuple[int, int], templates_path: Path, inversion_interval: int,
        cadence_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        bl: Fraction = bar_length(metre=metre)
        tp: TowerPlan = plan_tower(brief)
        assert total_bars * bl >= tp.end, (
            f"total_bars {total_bars} ({total_bars * bl} WN) is shorter than the "
            f"tour's {tp.end} WN -- fortspinnung self-sizes via resolve_total_bars() "
            f"(the driver calls it before planning); this fails only if the planner "
            f"was fed a smaller total_bars directly"
        )
        kj: list[tuple[int, str]] = key_journey(tp.plan, tp.onsets, total_bars, bl)
        # Zero SHARED cadences: the tour's own close is the single PAC (render_body).
        return kj, []

    # --- Seam 2b: spans ---------------------------------------------------

    def build_spans(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSpans:
        bl: Fraction = bar_length(metre=brief.metre)
        tp: TowerPlan = plan_tower(brief)
        figs = figurations(tp.plan, total_bars)
        validate_fortspinnung_invariants(figs, total_bars)
        return PlanSpans(
            entries=[], episodes=[], figurations=figs,
            harmonic_grid=build_grid(tp.plan, tp.onsets, tp.spans, total_bars, bl),
        )

    # --- Seam 3b: render -----------------------------------------------------

    def render_model_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        # #0152 convergence: the tower no longer renders through its own model seam.
        # Its body is ONE continuous FigurationSpec, rendered by the SHARED
        # FigurationModel.render_body (via render_continuous_span) -- so the two
        # figuration idioms share one render path. FortspinnungModel now contributes
        # PLANNING seams only (resolve_total_bars, plan_spine, build_spans,
        # journey_labels); this render seam is unreachable, because
        # FigurationModel.render_body handles the continuous span WITHOUT delegating
        # render. Kept only to satisfy the abstract CompositionModel contract.
        assert False, (
            "FortspinnungModel.render_body is unreachable after #0152: the shared "
            "FigurationModel.render_body renders the continuous tower span via "
            "render_continuous_span. The tower model contributes planning seams "
            "only -- nothing should route rendering here."
        )
