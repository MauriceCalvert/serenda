"""The periodic composition_model -- the dances (binary form, metric gait).

genre_pluralism.md S4 (design doc retired at 6d27e2b8): spine = a metric gait,
relation = symmetric phrasing
in binary form, time-governor = binary tonal motion I->V || V->I. Genres: the
dance presets minuet, bourree, hornpipe and sarabande (the gigue, gavotte,
allemande and courante presets were culled at ca21c0b0).

This is M2, staged as the prelude (M1) was -- one thing at a time
(genre_phases law). **Probe 1 introduced the binary symmetric FORM** (two
equal halves split by a medial dominant cadence, returning to a final tonic
PAC) and was ruled by ear: the form alone does not read as a distinct genre.
**Probe 2 builds the GAIT** -- the dance's identity proper: triple metre and a
phrased melody-over-accompaniment surface (gait_renderer), in place of the
figure-over-bass. That is what turns the binary form into a minuet. Both
probes were recorded in docs/Tier3_Design/periodic_probe.md (design doc retired
at 6d27e2b8).
"""

from common.domain_register import RegisterFrame
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from close.close_append import append_final_cadence, piece_total_bars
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
from common.constants import (
    CADENCE_INTERIOR_WEIGHTS,
    CADENCE_SLOT_DOUBLE_BAR,
    CADENCE_SLOT_FINAL,
    CADENCE_SLOT_PHRASE_ANTECEDENT,
    CADENCE_SLOT_SPAN_END,
    GAIT_PEAK_FRACTION_CHOICES,
    GAIT_PEAK_STEPS_CHOICES,
    GAIT_PROGRESSION_CYCLES,
    GAIT_VARIANT_RANK_SPACE,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from planner.figuration_span_plan import figuration_spans
from register.skeleton import tonic_pedal_midi
from gait.gait_parts import gait_parts
from gait.gait_renderer import render_gait
from planner import arc_planner, cadence_planner
from planner.cadence_final_draw import FinalCadenceRequest
from planner.binary_plan import plan_for_piece
from planner.figure_plan import figure_plan_for_piece
from planner.grip_plan import grip_body_bars, trace_grip_plan
from common.domain_figure_plan import FigurePlan
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant, key_at_bar
from planner.binary_phrases import MIN_PHRASE_BARS, PhrasePlan, plan_phrases
from planner.phrase_line import draw_arpeggios, span_variants
from planner.phrase_head_owners import draw_heads
from composition_model.periodic_heads import headed_arches, kopfmotiv, owner_heads
from common.domain_metric_grouping import MetricGrouping
from common.domain_presence import PresenceRest
from planner.phrase_figures import restated_figures
from planner.phrase_material import restated_progressions
from planner.binary_phrases_load import load_binary_phrases
from cadence.cadence_template import bass_harmonic_rhythm, load_cadence_template
from common.constants import CADENCE_TEMPLATES_PATH
from planner.harmonic_grammar import DOMINANT_CLOSE
from planner.plan_invariants import validate_periodic_invariants
from planner.progression_planner import plan_figuration_progression
from rng import RngSource
from tracer import NULL_TRACER, Tracer

# A binary dance's medial DOUBLE-BAR close is now a LIGHT interior gesture (the
# cadence redesign, D017: a comma marks the modulation to the dominant without the
# old 2-bar ceremonial anvil), so it spans one (occasionally two) bars. The FINAL
# close may be 2 bars (neighbour/turn/tenth/finale/piana) or the 3-bar grande
# (template-driven span). The span-aware layout (planner.figuration_span_plan) fills
# the body around whatever the cadences consume.
_MEDIAL_CADENCE_SPANS: frozenset[int] = frozenset({1, 2})
_FINAL_CADENCE_SPANS: frozenset[int] = frozenset({2, 3})


def _binary_cadence(
    *, bar: int, slot: str, local_key: str, arc: DramaturgicArc,
    scoring: Scoring, body_bars: int, metre: tuple[int, int], templates_path: Path,
    inversion_interval: int, cadence_rng: "RngSource", final: FinalCadenceRequest | None,
    carried: bool = False, exclude: frozenset[str] = frozenset(), interior_type: str | None = None,
    recent: tuple[str, ...] = (),
) -> CadenceSpec:
    """One of the binary dance's two structural cadences through the shared family pipeline. Its
    tension and register seat read the BODY's arc at ``bar`` (``total_bars=body_bars``: the arc is
    the body's, S4.3); the final is then appended past the body by the caller. ``final`` is the
    model's request for the FINAL slot (drawn off its own stream, #0346) and None for the medial. ``carried`` and
    ``exclude`` are a phrase close's (`cadence_planner.build_cadence_spec`: the running comma, a gesture not yet
    sounded while one is fresh, else not the last), and ``interior_type`` the close it names (an imperfect or a
    deceptive one)."""
    return cadence_planner.build_cadence_spec(
        bar=bar, slot=slot, local_key=local_key,
        tension=arc_planner.tension_at(arc=arc, bar=bar),
        arc=arc, scoring=scoring, total_bars=body_bars, metre=metre,
        templates_path=templates_path, final=final,
        inversion_interval=inversion_interval, cadence_rng=cadence_rng, carried=carried, exclude=exclude,
        interior_type=interior_type, recent=recent,
    )


def _phrase_plan(*, brief: ResolvedBrief, medial: CadenceSpec, final: CadenceSpec) -> PhrasePlan:
    """The piece's PHRASE PLAN (`planner.binary_phrases`, P1-P2): its halves the medial's and the final's. Pure, so the
    spine (the closes) and the spans (the returns' material) derive the same plan."""
    return plan_phrases(
        table=load_binary_phrases(slice_name=brief.plan_models),
        halves=((1, medial.bar - medial.bars + 1, medial.bar), (medial.bar + 1, final.bar - final.bars + 1, final.bar)),
        seed=brief.seed)


def _structural(*, cadences: list[CadenceSpec], medial_bars: tuple[int, int]) -> tuple[CadenceSpec, CadenceSpec]:
    """(medial, final): the last close at or before the double bar, and the final (`validate_periodic_invariants`)."""
    by_bar: list[CadenceSpec] = sorted(cadences, key=lambda c: c.bar)
    return [c for c in by_bar[:-1] if c.bar <= medial_bars[1]][-1], by_bar[-1]


def _phrase_closes(
    *, brief: ResolvedBrief, key_journey: list[tuple[int, str]], medial: CadenceSpec, final: CadenceSpec,
    body_bars: int, arc: DramaturgicArc,
    scoring: Scoring, metre: tuple[int, int], templates_path: Path, inversion_interval: int, cadence_rng: "RngSource",
    tracer: Tracer,
) -> list[CadenceSpec]:
    """The PHRASE PLAN's interior closes (scarlatti_phrase_design.md S2.1, P1): each half closes about every five
    bars before its structural close, as Scarlatti's do. Each close is a LIGHT interior gesture in the key the journey
    holds at its bar, of the type the plan drew -- a half close the `phrase-antecedent` slot (the dominant), a perfect,
    imperfect or deceptive close the `span-end` slot -- drawn off the shared cadence stream after the medial, in bar
    order. A genre that CARRIES its
    interior cadences (`carry_interior_cadence`, D017 as ruled 2026-09-19: light means thinned, not halted) sounds each
    authentic close as the running comma, never repeating a gesture while another is fresh; the medial, the half's
    own close at the double bar, keeps its stamp."""
    plan: PhrasePlan = _phrase_plan(brief=brief, medial=medial, final=final)
    closes = plan.closes
    specs: list[CadenceSpec] = []
    sounded: list[str] = []
    for close in closes:
        spec: CadenceSpec = _binary_cadence(
            bar=close.bar, slot=CADENCE_SLOT_PHRASE_ANTECEDENT if close.kind == "HC" else CADENCE_SLOT_SPAN_END,
            local_key=key_at_bar(key_journey=key_journey, bar=close.bar), arc=arc, scoring=scoring,
            body_bars=body_bars, metre=metre, templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, final=None, carried=brief.carry_interior_cadence, exclude=frozenset(sounded),
            interior_type=close.kind if close.kind in ("IAC", "DC") else None, recent=tuple(sounded))
        sounded.append(str(spec.template))
        assert spec.bars < MIN_PHRASE_BARS, (
            f"the phrase close at bar {close.bar} stamps {spec.bars} bars ({spec.template}); the phrase plan leaves "
            f"{MIN_PHRASE_BARS - 1} bar(s) of music before a close, so an interior close must span fewer than "
            f"{MIN_PHRASE_BARS} -- declare a one-bar interior template for this metre")
        specs.append(spec)
    tracer.trace_decision(
        f"L1 Phrases: {len(specs)} interior closes "
        + " ".join(f"{s.bar}{s.cadence_type}({s.local_key})" for s in specs))
    return specs


def _arrival_close(
    *, fg: FigurationSpec, cadences: list[CadenceSpec], metre: tuple[int, int],
) -> tuple[int, ...] | None:
    """The terminal contract of a span that hands to a DOWNBEAT ARRIVAL (templates.yaml `arrivo_*`: an interior stamp
    whose bass is one degree, the arrival alone): the span's last bar is the arrival's dominant, ``(5,)``, so the close
    is V | I across the barline with the tonic -- or the deceptive vi -- on the downbeat. None (the default contract)
    before every other stamp, and before a half arrival, which a span's tonic approaches as it approached the stamp."""
    nxt: CadenceSpec | None = next((c for c in cadences if c.bar - c.bars + 1 == fg.start_bar + fg.bars), None)
    if nxt is None or nxt.slot != CADENCE_SLOT_SPAN_END or nxt.retrieved is not None:
        return None
    template = load_cadence_template(templates_path=CADENCE_TEMPLATES_PATH, name=str(nxt.template), metre=metre)
    return DOMINANT_CLOSE if len(bass_harmonic_rhythm(template=template)) == 1 else None


def _medial_contract(
    *, brief: ResolvedBrief, cadences: list[CadenceSpec], total_bars: int,
) -> tuple[str, tuple[int, int]]:
    """(the medial's key, the bars it may close on): a dance's dominant within a bar of the midpoint, or the binary
    plan's own medial at its double bar -- re-derived by the same pure call the spine drew it with."""
    if not brief.plan_models:
        return dominant(brief.home_key), (total_bars // 2 - 1, total_bars // 2 + 1)  # lawcheck: L028 a bar count halved, then widened by one bar either side
    final_bars: int = next(c.bars for c in cadences if c.slot == CADENCE_SLOT_FINAL)
    plan = plan_for_piece(slice_name=brief.plan_models, home_key=brief.home_key, body_bars=total_bars - final_bars,
                          piece_bars=total_bars, medial_span_max=max(_MEDIAL_CADENCE_SPANS), seed=brief.seed)
    return plan.medial_key, (plan.double_bar, plan.double_bar)


def _drone_pitch(
    *, brief: ResolvedBrief, scoring: Scoring,
) -> int | None:
    """The fixed drone-pedal pitch for a bass_drone periodic genre (the Rameau
    musette): the HOME key's tonic placed in the bass instrument's register, or
    None when the genre declares no drone (so the spec's drone_pitch stays None and
    the gait bass is byte-identical). Computed once, from the home key, so every
    gait span re-strikes the SAME pitch -- a bagpipe drone under the moving
    harmony, not the per-bar chord root. The drone is a REGISTER fact: it rides the
    formation's FOUNDATION (the gait's bass part, ``gait.gait_parts``) at its seat
    target, not "the voice that is not the lead" (#0156). Its part and seat reads
    are ``gait_parts``', the same pure call ``render_model_body`` makes on the same
    scoring (nvoice_parts.md S10.6 item 135)."""
    if not brief.bass_drone:
        return None
    _melody, bass = gait_parts(scoring=scoring)
    return tonic_pedal_midi(
        key=brief.home_key, target_midi=bass.seat_midi,
        inst_low=bass.instrument.sounding_low, inst_high=bass.instrument.sounding_high,
    )


def _sings_head(*, brief: ResolvedBrief) -> bool:
    """Whether the genre's surface deployment sings a planner-drawn head (surface_deploy.HEAD_DEPLOYMENTS)."""
    if brief.surface is None:
        return False
    from surface.surface_deploy import HEAD_DEPLOYMENTS
    return brief.surface.deployment in HEAD_DEPLOYMENTS


def _surface_variant(
    *, variant: GaitVariant, pair: GeneratedSubjectPair, scoring: Scoring, total_bars: int,
) -> GaitVariant:
    """The variant a head-singing surface reads: the subject's Kopfmotiv as the head (its signed diatonic intervals
    and their durations, D020), and the register targets every bar of the piece -- the gait's own seat targets
    (`gait_parts`), so the surface seats where the gait did; the arch rides the goals (surface_figure)."""
    intervals, durations = kopfmotiv(pair)
    melody, bass = gait_parts(scoring=scoring)
    return replace(
        variant, head_name="kopfmotiv", head_intervals=intervals, head_durations=durations,
        register_targets=(melody.seat_midi,) * total_bars, bass_targets=(bass.seat_midi,) * total_bars)


def _departure(
    *, fg: FigurationSpec, plan: FormalPlan, brief: ResolvedBrief, scoring: Scoring, bar_length: Fraction,
    lead_part: int,
) -> int | None:
    """The first lead pitch of the cadence stamp that begins where the span ends, as the cadence stage will sound
    it (`driver_pipeline.cadence_notes`, the one home of a cadence's sound; plan-time facts only), or None when no
    stamp begins there."""
    from driver_pipeline import cadence_notes
    end: Fraction = (fg.start_bar - 1 + fg.bars) * bar_length
    for c in plan.cadences:
        notes: list[Note] = [n for n in cadence_notes(spec=c, plan=plan, brief=brief, scoring=scoring)
                             if n.voice == lead_part]
        if notes and min(n.onset for n in notes) == end:
            return min(notes, key=lambda n: n.onset).pitch
    return None


def _stamp_notes(*, plan: FormalPlan, brief: ResolvedBrief, scoring: Scoring) -> list[list[Note]]:
    """Each cadence stamp's notes as the cadence stage will sound them (`driver_pipeline.cadence_notes`, the one
    home of a cadence's sound; plan-time facts only), one list per stamp."""
    from driver_pipeline import cadence_notes
    return [notes for c in plan.cadences
            if (notes := cadence_notes(spec=c, plan=plan, brief=brief, scoring=scoring))]


class PeriodicModel(CompositionModel):
    name = "periodic"

    # --- Seam 1: resolve -----------------------------------------------------

    def resolve_knobs(self, *, merged: dict, thematic_voices: int) -> ModelKnobs:
        # A periodic genre states no subject; supply inert, schema-valid defaults
        # so the shared ResolvedBrief stays typed. They are still read from `merged`
        # rather than hardcoded, so a genre that pins subject_length_bars or
        # archetype_bias in its YAML is honoured rather than silently overridden.
        return ModelKnobs(
            subject_length_bars=int(merged.get("subject_length_bars", 1)),
            inversion_distances=[7] * (thematic_voices - 1),  # lawcheck: L029 inert schema placeholder -- a periodic genre states no subject, so nothing draws or reads it
            stretto="none",  # lawcheck: L029 inert schema placeholder -- a periodic genre states no subject, so nothing draws or reads it
            opening_degree=1,  # lawcheck: L029 inert schema placeholder -- a periodic genre states no subject, so nothing draws or reads it
            archetype_bias=list(merged.get("archetype_bias", ["scalar"])),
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
        # The binary tonal motion I -> V || V -> I. This fills the (otherwise
        # unused on this path) subject_key_path; plan_spine builds the
        # bar-anchored journey itself so the dominant lands at the midpoint.
        return [tonic, dominant_label, tonic]

    def emit_warnings(
        self, *, merged: dict, stretto: str, archetype: str,
    ) -> None:
        return None

    # --- Seam 3a: content ----------------------------------------------------

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
    ) -> GeneratedSubjectPair | None:
        # A dance states no subject: its identity is its gait, not a stated theme. A genre whose SURFACE
        # deployment sings a head (the essercizio genre's `sequence_head`, scarlatti_genre.md S4 G3) draws one
        # here, from the subject source (D020) -- composed on demand, as the committed library holds 4/4 frames
        # only -- and its Kopfmotiv becomes the head (build_spans). Lazy imports: the gait path warms neither.
        if not _sings_head(brief=brief):
            return None
        from subject_source_dcp import DcpSubjectSource, pair_from_subject
        return pair_from_subject(DcpSubjectSource().generate_subject(brief=brief))

    # --- Seam 2 (pre): the final's motion policy (#0346) ------------------------

    def final_running_subdivision(
        self, *, rhythmic_archetype: str, continuous_flow: bool, base_subdivision: int,
    ) -> Fraction | None:
        """A binary dance closes on its family-drawn template -- the 2-bar close or the 3-bar
        grande -- whatever its affect's rhythmic archetype (a `running` Freude minuet included):
        the gait is not a running surface the close must keep, so it never retrieves a gesture."""
        return None

    def final_frame_authentic(self) -> bool:
        """False: a dance never retrieves a Bach final (above), so no landing frame is drawn to ask."""
        return False

    # --- Seam 2a: spine (binary I->V || V->I, the override) ---------------------

    def plan_spine(
        self,
        *,
        brief: ResolvedBrief,
        pair: GeneratedSubjectPair | None,
        body_bars: int,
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
        dom_key: str = dominant(home_key)

        # The two structural cadences run through the family grammar (cadence redesign). The FINAL
        # comes first: it is planned at the body's last bar and APPENDED past it by the close
        # engine (close_append, unified_close.md Stage 3), so the PIECE is body + its span -- and
        # its span (the 2-bar close or the 3-bar grande) is known only once it is drawn. The binary
        # MIDPOINT is the piece's: the second half owns the final as the first owns the medial.
        # The final draws off its OWN seeded stream (`final_cadence_request`, #0346), so the medial
        # is the shared cadence stream's first draw.
        final: CadenceSpec = _binary_cadence(
            bar=body_bars, slot=CADENCE_SLOT_FINAL, local_key=home_key, arc=arc,
            scoring=scoring, body_bars=body_bars, metre=metre, templates_path=templates_path,
            inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            final=self.final_cadence_request(brief=brief, scoring=scoring))
        appended: list[CadenceSpec] = append_final_cadence(cadences=[final], body_bars=body_bars)
        piece_bars: int = piece_total_bars(body_bars=body_bars, cadences=appended)
        midpoint: int = piece_bars // 2

        # The key journey: tonic, tonicise the dominant only across the medial
        # cadence, then straight back to tonic -- the dominant region is the 2-bar
        # cadence alone (a weak modulation). The melody core took the full binary
        # tonal motion instead, opening its second half in V; that engine was
        # deleted under D3 with its env gate, so this is now the only journey.
        key_journey: list[tuple[int, str]] = [
            (1, home_key),
            (midpoint - 1, dom_key),
            (midpoint + 1, home_key),
        ]
        medial_bar, medial_key, medial_slot = midpoint, dom_key, CADENCE_SLOT_DOUBLE_BAR
        # A genre naming a measured BINARY PLAN as its `plan_models:` (scarlatti_genre.md S4 G1) draws its medial (a key or a half close at
        # home), its double bar and its key journey instead -- a real modulation in each half, not the dance's
        # two-bar tonicisation at the midpoint. Every dance names none and is byte-identical.
        if brief.plan_models:
            plan = plan_for_piece(slice_name=brief.plan_models, home_key=home_key, body_bars=body_bars,
                                  piece_bars=piece_bars, medial_span_max=max(_MEDIAL_CADENCE_SPANS), seed=brief.seed)
            key_journey = list(plan.key_journey)
            medial_bar, medial_key, medial_slot = plan.double_bar, plan.medial_key, plan.medial_slot

        # The medial is the binary DOUBLE-BAR slot, drawn as a LIGHT interior gesture (a comma
        # marking the I->V modulation, D017); the close is the FINAL slot, drawn as the genre's
        # final_family (authentic by default).
        medial: CadenceSpec = _binary_cadence(
            bar=medial_bar, slot=medial_slot, local_key=medial_key, arc=arc,
            scoring=scoring, body_bars=body_bars, metre=metre, templates_path=templates_path,
            inversion_interval=inversion_interval, cadence_rng=cadence_rng, final=None)
        # A genre planning from a measured slice closes its PHRASES too (the phrase plan, P1): the interior closes of
        # each half, drawn after the medial off the same stream. Every dance names no slice and is byte-identical.
        interiors: list[CadenceSpec] = _phrase_closes(
            brief=brief, key_journey=key_journey, medial=medial, final=appended[-1], body_bars=body_bars, arc=arc,
            scoring=scoring,
            metre=metre, templates_path=templates_path, inversion_interval=inversion_interval,
            cadence_rng=cadence_rng, tracer=tracer) if brief.plan_models else []
        cadences: list[CadenceSpec] = sorted([medial, *interiors, *appended], key=lambda c: c.bar)
        for c in cadences:
            if c.slot == CADENCE_SLOT_FINAL:
                assert c.bars in _FINAL_CADENCE_SPANS, (
                    f"the binary dance's FINAL close must span "
                    f"{sorted(_FINAL_CADENCE_SPANS)} bars (2-bar close or 3-bar grande); "
                    f"got {c.bars} ({c.template})"
                )
            else:
                assert c.bars in _MEDIAL_CADENCE_SPANS and c.weight in CADENCE_INTERIOR_WEIGHTS, (
                    f"the binary dance's medial or phrase {c.slot} close must be a LIGHT interior "
                    f"gesture (D017: weight in {sorted(CADENCE_INTERIOR_WEIGHTS)}, spanning "
                    f"{sorted(_MEDIAL_CADENCE_SPANS)} bars); got {c.bars} bars, weight "
                    f"{c.weight!r} ({c.template})"
                )
        return key_journey, cadences

    # --- Seam 2b: spans ---------------------------------------------------

    def build_spans(
        self,
        *,
        brief: ResolvedBrief,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        arc: DramaturgicArc,
        cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]],
        total_bars: int,
        content_rng: "RngSource",
        tracer: Tracer = NULL_TRACER,
        register_frame: "RegisterFrame | None",
    ) -> PlanSpans:
        # The binary spine's spans, then the per-piece seed-driven variety
        # (A005, planner-drawn, replayed deterministically). Two independent
        # axes, both stamped on EVERY span (a minuet keeps one identity):
        #   - HARMONY: one root-degree progression cycle from the repertoire, so
        #     two minuets in the same key differ in their phrase harmony, not
        #     only the surface (the operator's "same harmonic model" verdict).
        #   - MELODY: one GaitVariant (motif/cadence-cell rank, arch peak), so
        #     the tune's rhythm and contour vary. The renderer maps each rank
        #     onto whatever legal candidates exist -- there is no illegal draw.
        figurations: list[FigurationSpec] = figuration_spans(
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
        # The fixed drone pedal (the Rameau musette bass_drone idiom): computed
        # ONCE from the HOME key so every gait bar of every span re-strikes the
        # SAME home-tonic pitch (a bagpipe drone) under the moving harmony, not the
        # per-bar chord root. None when the genre declares no drone (byte-identical).
        drone_pitch: int | None = _drone_pitch(brief=brief, scoring=scoring)
        # A head-singing SURFACE (scarlatti_genre.md S4 G3) reads the drawn head and the piece's figure plan; every
        # dance draws neither and is byte-identical. The figure plan is the genre's measured table for its metre,
        # in the slice it plans from (`plan_models:`), drawn on its own stream.
        figure_plan: FigurePlan | None = None
        presence_rests: tuple[PresenceRest, ...] = ()
        metric_groupings: tuple[MetricGrouping, ...] = ()
        arches: dict[int, GaitVariant] = {}
        if _sings_head(brief=brief):
            assert pair is not None, "a head-singing surface draws its subject in generate_pair (D020)"
            assert brief.plan_models, (
                "a head-singing surface draws its figure plan from the slice the genre plans from; declare "
                "`plan_models:` in the genre YAML")
            variant = _surface_variant(variant=variant, pair=pair, scoring=scoring, total_bars=total_bars)
            tracer.trace_decision(f"L1 Head: the subject's Kopfmotiv, intervals {list(variant.head_intervals)}")
            # The GRIP plan (G3d, scarlatti_grips/design.md S6.4) rides the figure plan, drawn over the body bars on
            # its own streams; a `grip: none` surface draws none, so its plan and trace are unchanged.
            phrase_plan = _phrase_plan(brief=brief, **dict(zip(("medial", "final"), _structural(
                cadences=cadences, medial_bars=_medial_contract(brief=brief, cadences=cadences,
                                                                total_bars=total_bars)[1]))))
            # The grips are drawn BY PHRASE (P3): per phrase, whether each hand chords, where and how persistently.
            figure_plan = figure_plan_for_piece(slice_name=brief.plan_models, metre=brief.metre,
                                                total_bars=total_bars, seed=brief.seed,
                                                grip_bars=grip_body_bars(recipe=brief.surface, figurations=figurations),
                                                phrases=tuple((p.first - 1, p.last - 1) for p in phrase_plan.phrases),
                                                textures=dict(load_binary_phrases(slice_name=brief.plan_models).texture))
            trace_grip_plan(tracer=tracer, plan=figure_plan)
            # The LINE per phrase (P4): each span's own early-peaking arch, and the free bars that break into chords.
            phrase_table = load_binary_phrases(slice_name=brief.plan_models)
            figure_plan = draw_arpeggios(plan=figure_plan, table=phrase_table, seed=brief.seed)
            arches = {fg.start_bar: v for fg, v in zip(figurations, span_variants(
                figurations=figurations, variant=variant, table=phrase_table, seed=brief.seed))}
            # Several HEADS (H1): each phrase sings its owner's subject's Kopfmotiv -- a new phrase its own, a return
            # its source's.
            owners = draw_heads(plan=phrase_plan, table=phrase_table, seed=brief.seed)
            heads = owner_heads(brief=brief, pair=pair, owners=owners, reach_up=phrase_table.heads.reach_up,
                                reach_down=phrase_table.heads.reach_down, unison=phrase_table.heads.unison)
            arches = headed_arches(figurations=figurations, arches=arches, plan=phrase_plan, owners=owners,
                                   heads=heads)
            tracer.trace_decision("L1 Heads: " + " ".join(
                f"{p.first}-{p.last}<-{phrase_plan.phrases[o].first}{list(heads[o][0])}"
                for p, o in zip(phrase_plan.phrases, owners)))
            # The phrase plan's MATERIAL (P2): each return restates its source's figures and grips, bar for bar; then
            # the two-tune topics over the spans the returns leave free (scarlatti_two_tunes.md S5.1).
            melody, bass = gait_parts(scoring=scoring)
            figure_plan, presence_rests, metric_groupings = restated_figures(plan=figure_plan, phrases=phrase_plan, figurations=figurations,
                                           slice_name=brief.plan_models, metre=brief.metre,
                                           deployment=brief.surface.deployment, seed=brief.seed,
                                           lead_part=melody.part, bass_part=bass.part,
                                           metric_feint=brief.metric_feint,
                                           tempo_bpm=brief.ornament_tempo_bpm(score_tempo_bpm=brief.tempo_bpm), tracer=tracer,
                                           turn_min_attack_ms=scoring.voice_capability(melody.part).turn_min_attack_ms
                                           if brief.surface.rhythm == "figure_cells" else None)
            tracer.trace_decision("L1 Phrase material: " + " ".join(
                f"{p.first}-{p.last}<-{phrase_plan.phrases[p.source].first}" for p in phrase_plan.phrases
                if p.source is not None))
        figurations = [
            replace(
                fg,
                gait_variant=arches.get(fg.start_bar, variant),
                # The grammar walks the interior now (campaign step 3). `cycle` -- one of
                # GAIT_PROGRESSION_CYCLES drawn per piece -- was the minuet's harmonic-variety
                # lever; the walk varies by seed on its own AND varies within the piece, which
                # a per-piece cycle never could. The endpoint contract is unchanged.
                # The span's OWN key (the planner's contract, `plan_figuration_progression`): a binary plan's spans
                # sound in the medial key, whose mode may differ (bIII of a minor home); a dance's dominant keeps
                # the home mode, so its degree classes -- and every dance -- are unchanged.
                progression=plan_figuration_progression(
                    span_bars=fg.bars, cycle=cycle, rng=content_rng, key=fg.from_key,
                    close=_arrival_close(fg=fg, cadences=cadences, metre=brief.metre),
                ),
                drone_pitch=drone_pitch,
                figure_plan=figure_plan,
            )
            for fg in figurations
        ]
        if figure_plan is not None:
            # ... and its source's harmony, span for span (`phrase_material.restated_progressions`).
            restated = restated_progressions(plan=phrase_plan, figurations=figurations)
            figurations = [replace(fg, progression=restated.get(fg.start_bar, fg.progression)) for fg in figurations]
        medial_key, medial_bars = _medial_contract(brief=brief, cadences=cadences, total_bars=total_bars)
        validate_periodic_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
            home_key=brief.home_key, medial_key=medial_key, medial_bars=medial_bars,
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
        return PlanSpans(
            entries=[],
            episodes=[],
            figurations=figurations,
            harmonic_grid=harmonic_grid,
            presence_rests=presence_rests,
            metric_groupings=metric_groupings,
        )

    # --- Seam 3b: render -----------------------------------------------------

    def render_model_body(
        self,
        *,
        brief: ResolvedBrief,
        plan: FormalPlan,
        pair: GeneratedSubjectPair | None,
        scoring: Scoring,
        bar_length: Fraction,
        tracer: Tracer,
    ) -> list[Note]:
        # Probe 2: the metric-gait surface -- a phrased melody over a light
        # bass (gait_renderer), filling each non-cadence span. This is the
        # dance's identity; the spans are the same figuration spans (covering
        # every non-cadence bar), now realised as a tune, not a figure. Its two
        # parts -- the melody the formation's first part, the bass its foundation,
        # each with its instrument and seat target -- are resolved ONCE per piece
        # and handed to every span (gait.gait_parts; nvoice_parts.md S10.6 item 135).
        melody, bass = gait_parts(scoring=scoring)
        notes: list[Note] = []
        stamps: list[list[Note]] = (_stamp_notes(plan=plan, brief=brief, scoring=scoring)
                                    if brief.surface is not None else [])
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            if brief.surface is not None:
                # The surface algebra (surface_algebra.md S7.3): ONE recipe-driven render_surface
                # replaces the bespoke per-idiom renderers when the genre declares a `surface:` block.
                # A guard-clause OPT-IN (early continue), so the bespoke ladder below is untouched and
                # byte-identical for every existing genre (brief.surface is None); a genre opts in via
                # its recipe, ear-gated. Lazy import so the OFF path warms no surface machinery.
                from surface.surface_render import render_surface
                # `placed` = the piece rendered SO FAR (spans are sorted by start_bar), so a surface
                # producer can veto its first note against the previous span's tail across the stateless
                # per-span seam (#0122; continuo_realization.md S2.3). Ignored by the melody-first
                # producers; the continuo companion consumes it. It holds the cadence stamps that END by the
                # span's start too, as the cadence stage will sound them (plan-time facts, `_stamp_notes`), and
                # `following` is the stamp that begins where the span ends: the moving bass's loop refusal reads
                # the bass stream across both (#528: one-bar spans between three identical `arrivo` stamps looped
                # the left hand, the third copy completed by the stamp).
                start: Fraction = (fg.start_bar - 1) * bar_length
                end: Fraction = start + fg.bars * bar_length
                sounded: list[Note] = notes + [n for s in stamps for n in s if n.onset + n.duration <= start]
                following: list[Note] = next((s for s in stamps if min(n.onset for n in s) == end), [])
                # `departure`: the first lead pitch of the cadence stamp the span runs into, so a deployment can
                # arrive at it (scarlatti_genre.md S4 G3: the gait leapt a major seventh into each leading note).
                surface_notes: list[Note] = render_surface(
                    recipe=brief.surface, spec=fg, scoring=scoring, bar_length=bar_length,
                    metre=brief.metre, harmonic_grid=plan.harmonic_grid, tracer=tracer, placed=sounded,
                    presence_rests=plan.presence_rests, following=following,
                    departure=_departure(fg=fg, plan=plan, brief=brief, scoring=scoring, bar_length=bar_length,
                                         lead_part=melody.part),
                )
                notes.extend(surface_notes)
                tracer.trace_render_span(spec=fg, notes=surface_notes, plan=plan)
                continue
            gait_notes: list[Note] = render_gait(
                spec=fg, melody=melody, bass=bass, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                tracer=tracer,
            )
            notes.extend(gait_notes)
            tracer.trace_render_span(spec=fg, notes=gait_notes, plan=plan)
        return notes

    # --- Seam 3c: performance (A004) -----------------------------------------

    def reprise_bars(self, *, plan: FormalPlan) -> list[tuple[int, int]]:
        # The dance is performed ONCE -- NO reprises (operator 2026-07-10). A004
        # sounds a reprise only in the .mid/FLAC, but the notation writers draw no
        # repeat barline, so a repeated ||: A :||: B :|| dance rendered at TWICE
        # the length of its engraved score with nothing in the score to show the
        # repeat. The dance now renders each-span-once, so the .mid/FLAC match
        # the .note / .mxl / .pdf exactly (like the through-composed models).
        return []
