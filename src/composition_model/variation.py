"""The variation/ground composition_model -- the chaconne (M3).

genre_pluralism.md S4/S9: spine = a fixed bass/harmonic substrate (the
ground), relation = a freshly composed surface each cycle, time-governor =
the ground's cycle. Genres: chaconne, passacaglia, folia, partite diverse.
The MOST engine-native model -- a ground is exactly what the harmonic grid
already is, so the form is the grid stated as a short closed progression and
repeated, while the upper voice is composed anew every cycle (GP-4: the
recurrence is of a substrate, not of notes -- composition, not an A004 repeat).

Staged as M1/M2 were -- one thing at a time (genre_phases law). The whole
identity is the GROUND + VARIATIONS surface (ground_renderer): a fixed ground
bass under an upper voice whose animation builds across the cycles. There is
no separate "form-only" probe because, unlike the binary dance, the form and
the surface are the same object here -- the ground.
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
from cadence.cadence_policy import CadencePolicy, load_policy
from common.constants import (
    CADENCE_POLICY_PATH,
    CADENCE_SLOT_FINAL,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from figuration.ground_renderer import render_variation
from planner import arc_planner, cadence_planner
from planner.harmonic_planner import plan_harmonic_grid
from planner.plan_invariants import validate_variation_invariants
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# The final PAC of a ground spans the full two bars (the ground's closing V -> i).
_CADENCE_BARS: int = 2


def _ground_spans(
    home_key: str, total_bars: int, ground: tuple[int, ...],
) -> list[FigurationSpec]:
    """Tile the body (every bar but the final two-bar cadence) with whole
    ground cycles from bar 1. Each cycle carries the ground degrees as its
    through-composed progression, so plan_harmonic_grid lays the SAME substrate
    every cycle -- the recurring ground (harmonic for a chaconne, a bass line for a
    passacaglia, per the genre's `ground:`). The last cycle hands its closing to
    the final cadence, completing the harmonic period without retrogression."""
    ground_len: int = len(ground)
    body_bars: int = total_bars - _CADENCE_BARS
    assert body_bars >= 1, (
        f"variation total_bars {total_bars} leaves no room for a ground cycle "
        f"before the {_CADENCE_BARS}-bar final cadence"
    )
    spans: list[FigurationSpec] = []
    bar: int = 1
    while bar <= body_bars:
        cycle_bars: int = min(ground_len, body_bars - bar + 1)
        spans.append(FigurationSpec(
            start_bar=bar, bars=cycle_bars, from_key=home_key, lead_voice=0,
            progression=ground[:cycle_bars],
        ))
        bar += cycle_bars
    return spans


class VariationModel(CompositionModel):
    name = "variation"

    # --- Seam 1: resolve -----------------------------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # The variation model states no subject; supply inert, schema-valid
        # defaults so the shared ResolvedBrief stays typed (no knob is read).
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
        # A ground is tonic-anchored: the harmony recurs in one key for the
        # whole piece (the modulation lives INSIDE the ground's i -> iv -> V ->
        # i, not across cycles). One label; plan_spine pins the single-key
        # journey itself.
        return [tonic]

    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        return None

    # --- Seam 3a: content ----------------------------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        return None

    # --- Seam 2a: spine (single-key ground + one final PAC) ------------------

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
        cadence_rng: "RngSource",
        tracer: Tracer = NULL_TRACER,
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        home_key: str = brief.home_key

        # The whole piece sounds in the tonic -- the ground does not modulate
        # (its V is a within-key dominant, not a tonicised key region).
        key_journey: list[tuple[int, str]] = [(1, home_key)]

        # One structural cadence: the final PAC (the ground's closing V -> i,
        # ornamented by the canonical policy -- finding #0071). A chaconne is
        # continuous; there is no medial cadence.
        policy: CadencePolicy = load_policy(CADENCE_POLICY_PATH)
        cadences: list[CadenceSpec] = [
            cadence_planner.build_cadence_spec(
                bar=total_bars, slot=CADENCE_SLOT_FINAL, local_key=home_key,
                tension=arc_planner.tension_at(arc=arc, bar=total_bars),
                arc=arc, scoring=scoring, total_bars=total_bars, metre=metre,
                templates_path=templates_path, policy=policy,
                inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            ),
        ]
        assert all(c.bars == _CADENCE_BARS for c in cadences), (
            "the fixed-ground variation's final close must be a 2-bar cadence: a "
            "regular ground cycle has no room for the 3-bar grande (cadence_notes.md "
            "P3 kept variation on 2-bar). The current ground briefs are all MINOR, "
            "so the major-only grande/piana are gated out and the close is always "
            "the 2-bar cadenza_finale. If a MAJOR ground is ever added, decide how a "
            "grande final aligns with the ground cycle before relaxing this -- do not "
            "just widen the span. "
            f"Got {[(c.template, c.bars) for c in cadences]}."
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
        content_rng: "RngSource",  # unused: the chaconne's variation is
                                       # COMPUTED from the cycle index (D005),
                                       # not seed-drawn (a ground is fixed)
        tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        figurations: list[FigurationSpec] = _ground_spans(
            home_key=brief.home_key, total_bars=total_bars,
            ground=brief.ground_degrees,
        )
        validate_variation_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
            ground_len=len(brief.ground_degrees),
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey,
            cadences=cadences,
            entries=[],
            episodes=[],
            total_bars=total_bars,
            metre=brief.metre,
            figurations=figurations,
            tracer=tracer,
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
        tracer: Tracer,
    ) -> list[Note]:
        # The ground + variations: each span is one cycle of the fixed ground
        # bass under a freshly composed upper voice whose density follows the
        # cycle index (the chaconne's terraced build). The cycle index is the
        # span's position in the body, so the build is a pure function of the
        # plan (D005/A005).
        spans: list[FigurationSpec] = sorted(
            plan.figurations, key=lambda f: f.start_bar,
        )
        n_cycles: int = len(spans)
        notes: list[Note] = []
        # The closing (bass, melody) of each cycle, threaded into the next so
        # the cycle-boundary stays parallel-clean even where the dominant prep
        # moves the ground under the seam (the final cycle's cadential lead-in).
        prev_seam: tuple[int, int] | None = None
        for cycle_index, fg in enumerate(spans):
            cycle_notes: list[Note] = render_variation(
                spec=fg, cycle_index=cycle_index, n_cycles=n_cycles,
                scoring=scoring, bar_length=bar_length, metre=brief.metre,
                harmonic_grid=plan.harmonic_grid, prev_seam=prev_seam,
                tracer=tracer,
            )
            notes.extend(cycle_notes)
            tracer.trace_render_section(spec=fg, notes=cycle_notes, plan=plan)
            bass_line: list[Note] = [n for n in cycle_notes if n.voice == 1]
            mel_line: list[Note] = [n for n in cycle_notes if n.voice == 0]
            prev_seam = (bass_line[-1].pitch, mel_line[-1].pitch)
        return notes

    # --- Seam 3c: performance (A004) -----------------------------------------

    def reprise_bars(self, *, plan: FormalPlan) -> list[tuple[int, int]]:
        # Through-composed: the ground's recurrence is composition (each cycle
        # is freshly written over the substrate), not an A004 repeat sign. The
        # piece is performed once, start to finish (genre_pluralism.md S9).
        return []
