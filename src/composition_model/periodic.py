"""The periodic composition_model -- the dances (binary form, metric gait).

genre_pluralism.md S4: spine = a metric gait, relation = symmetric phrasing
in binary form, time-governor = binary tonal motion I->V || V->I. Genres: the
suite dances (minuet, gigue, bourree, gavotte, sarabande, allemande,
courante).

This is M2, staged as the prelude (M1) was -- one thing at a time
(genre_phases law). **Probe 1 introduced the binary symmetric FORM** (two
equal halves split by a medial dominant cadence, returning to a final tonic
PAC) and was ruled by ear: the form alone does not read as a distinct genre.
**Probe 2 builds the GAIT** -- the dance's identity proper: triple metre and a
phrased melody-over-accompaniment surface (gait_renderer), in place of the
figure-over-bass. That is what turns the binary form into a minuet. See
docs/Tier3_Design/periodic_probe.md.
"""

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
from common import voice_layout
from common.voice_layout import VoiceLayout
from common.constants import (
    CADENCE_POLICY_PATH,
    CADENCE_SLOT_DOUBLE_BAR,
    CADENCE_SLOT_FINAL,
    FIGURATION_LOWER_TARGET_MIDI,
    GAIT_CONTOURS,
    GAIT_DENSITY_CHOICES,
    GAIT_PEAK_FRACTION_CHOICES,
    GAIT_PEAK_STEPS_CHOICES,
    GAIT_PROGRESSION_CYCLES,
    GAIT_REGISTER_OFFSETS,
    GAIT_VARIANT_RANK_SPACE,
    PERIODIC_CIRCLE_OF_FIFTHS,
    PERIODIC_CIRCLE_OUT_STEPS,
    PERIODIC_USE_FORTSPINNUNG,
    PERIODIC_USE_MELODY_CORE,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSpans
from composition_model.figuration import _figuration_spans
from composition_model.periodic_arioso import draw_arioso_spans
from composition_model.periodic_development import _mark_development_span
from figuration._skeleton import tonic_pedal_midi
from figuration.gait_renderer import render_gait, render_gait_development
from subject_source import DEFAULT_SUBJECT_SOURCE
from planner import arc_planner, cadence_planner
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant, subdominant
from planner.plan_invariants import (
    validate_periodic_continuous_invariants,
    validate_periodic_invariants,
)
from planner.progression_planner import plan_figuration_progression
from rng import RngSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

# A binary dance's medial DOUBLE-BAR close is a 2-bar full cadence; the FINAL
# close may be 2 bars (finale/piana) or the 3-bar grande (template-driven span,
# cadence_notes.md P3). The span-aware span layout (_figuration_spans) fills
# the body around whatever the cadences consume, so a 3-bar final just shortens
# the second-half body run.
_CADENCE_BARS: int = 2
_FINAL_CADENCE_SPANS: frozenset[int] = frozenset({2, 3})

# The circle-of-fifths excursion (PERIODIC_CIRCLE_OF_FIFTHS) gives every key area
# at least this many bars, so a phrase of tune fits and the homecoming area
# comfortably covers the retransition plus the final cadence (<= 3 bars). The
# floor the anchor allocator asserts against the requested length.
_CIRCLE_MIN_AREA_BARS: int = 4


def _is_arioso(brief: ResolvedBrief) -> bool:
    """The cantabile-arioso surface idiom (arioso_prelude.md): a singing line over a
    pulsing triad on the circle-of-fifths continuous spine. Selected BRIEF-DRIVEN (the
    genre YAML's `idiom: arioso`), NOT by an env flag -- so an arioso genre is
    self-contained at audition. Every circle-spine gate below reads
    `PERIODIC_CIRCLE_OF_FIFTHS or _is_arioso(brief)`, so when the idiom is not arioso
    the predicate equals the legacy env flag and the dance path stays byte-identical."""
    return brief.idiom == "arioso"


def _circle_of_fifths_areas(home_key: str, out_steps: int) -> list[str]:
    """The key areas the excursion visits, in playing order: home, then
    *out_steps* areas each a fifth BELOW the last (subdominant -- the descending
    circle of fifths), then home again for the final cadence. Descending fifths is
    the smoothest route: each area's tonic is the next area's dominant, so every
    seam is an automatic V -> I. E.g. C, out_steps=3 -> [C, F, Bb, Eb, C]."""
    assert out_steps >= 1, (
        f"a circle-of-fifths excursion needs >= 1 outbound step, got {out_steps}"
    )
    areas: list[str] = [home_key]
    key: str = home_key
    for _ in range(out_steps):
        key = subdominant(key)
        areas.append(key)
    areas.append(home_key)
    return areas


def _circle_of_fifths_anchors(
    areas: list[str], total_bars: int,
) -> list[tuple[int, str]]:
    """Anchor the key areas to bars: (bar, key) pairs, ascending, first
    (1, home). Areas tile the whole piece evenly, the remainder spread across the
    OUTBOUND areas so the homecoming keeps a clean base-sized span (>= the final
    cadence). key_at_bar reads the last anchor <= a bar, so the home anchor before
    the final cadence keeps the close in the tonic."""
    n: int = len(areas)
    assert total_bars >= n * _CIRCLE_MIN_AREA_BARS, (
        f"a circle-of-fifths minuet through {n} key areas needs at least "
        f"{n * _CIRCLE_MIN_AREA_BARS} bars ({_CIRCLE_MIN_AREA_BARS}/area), got "
        f"{total_bars}; pass a larger --bars or fewer outbound steps "
        f"(SERENDA_PERIODIC_CIRCLE_STEPS)"
    )
    base: int = total_bars // n
    remainder: int = total_bars - base * n
    sizes: list[int] = [base] * n
    for i in range(remainder):
        sizes[i % (n - 1)] += 1  # widen outbound areas; homecoming stays = base
    anchors: list[tuple[int, str]] = []
    bar: int = 1
    for key, size in zip(areas, sizes):
        anchors.append((bar, key))
        bar += size
    assert bar == total_bars + 1, (
        f"key areas must tile {total_bars} bars exactly; tiled up to {bar - 1}"
    )
    return anchors


def _drone_pitch(
    *, brief: ResolvedBrief, scoring: Scoring,
) -> int | None:
    """The fixed drone-pedal pitch for a bass_drone periodic genre (the Rameau
    musette): the HOME key's tonic placed in the bass instrument's register, or
    None when the genre declares no drone (so the spec's drone_pitch stays None and
    the gait bass is byte-identical). Computed once, from the home key, so every
    gait span re-strikes the SAME pitch -- a bagpipe drone under the moving
    harmony, not the per-bar chord root. The drone is a REGISTER fact: it rides the
    layout's bass seat, not "the voice that is not the lead" (#0156)."""
    if not brief.bass_drone:
        return None
    layout: VoiceLayout = voice_layout.from_scoring(scoring=scoring)
    bass_inst = scoring.assignments[layout.bass]
    return tonic_pedal_midi(
        key=brief.home_key, target_midi=FIGURATION_LOWER_TARGET_MIDI,
        inst_low=bass_inst.sounding_low, inst_high=bass_inst.sounding_high,
    )


class PeriodicModel(CompositionModel):
    name = "periodic"

    # --- Seam 1: resolve -----------------------------------------------------

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # Most periodic genres state no subject; supply inert, schema-valid defaults
        # so the shared ResolvedBrief stays typed. The arioso idiom (alone among
        # periodic genres) DOES draw a subject-generator head, so it may pin
        # subject_length_bars/archetype_bias in its YAML -- read from merged with the
        # legacy defaults, so every existing periodic genre is byte-identical.
        return ModelKnobs(
            subject_length_bars=int(merged.get("subject_length_bars", 1)),
            inversion_distances=[7] * (voice_count - 1),
            stretto="none",
            opening_degree=1,
            codetta="none",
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
        # The arioso idiom's singing head is SUBJECT material, so it MUST come from the
        # subject generator (operator LAW 2026-07-13, rescoped 2026-08-04 to subject
        # material only -- a figuration FIGURE cell is mined from its slice instead, which
        # leaves this path unchanged): draw the pair here so build_spans can reduce
        # its kopfmotiv to the head cell (draw_arioso_spans). Every other periodic
        # genre states no subject and returns None (byte-identical).
        #
        # The arioso uses ONLY the kopfmotiv as its singing cell -- it needs no
        # multi-voice counterpoint. The 4-voice harpsichord RENDER would otherwise make
        # the generator solve three countersubjects (which does not survive), so the
        # head is drawn from a 2-VOICE sub-brief (one countersubject, reliably solvable,
        # the fortspinnung config). The rendering voice_count (4) is untouched.
        if _is_arioso(brief):
            sub_brief: ResolvedBrief = replace(
                brief, voice_count=2, inversion_distances=[7],
            )
            return DEFAULT_SUBJECT_SOURCE.generate(brief=sub_brief)
        return None

    # --- Seam 2a: spine (binary I->V || V->I, the override) ---------------------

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
        if PERIODIC_CIRCLE_OF_FIFTHS or _is_arioso(brief):
            # The continuous, modulating spine (operator 2026-07-08): the tune
            # spins DOWN the circle of fifths and back, cadencing only home. This
            # replaces the whole binary I->V || V->I spine below, so it returns
            # early -- the two time-governors do not mix. The arioso idiom rides
            # this spine brief-driven (arioso_prelude.md); no env flag needed.
            return self._plan_circle_of_fifths_spine(
                brief=brief, total_bars=total_bars, arc=arc, scoring=scoring,
                metre=metre, templates_path=templates_path,
                inversion_interval=inversion_interval, cadence_rng=cadence_rng,
            )
        home_key: str = brief.home_key
        dom_key: str = dominant(home_key)
        midpoint: int = total_bars // 2

        # The key journey. Legacy gait: tonic, tonicise the dominant only across
        # the medial cadence, then straight back to tonic -- the dominant region is
        # the 2-bar cadence alone (a weak modulation). The melody core takes the
        # full binary tonal motion (operator 2026-06-30: a piece must have an
        # audible KEY SHIFT): I -> V across the medial, the DEVELOPMENT half OPENS
        # in the dominant and stays there into its middle before returning to the
        # tonic ahead of the final cadence -- so the second half is genuinely in V
        # (its melody sounds the dominant's leading tone), not a tonic repeat of the
        # first. Gated so the OFF corpus is byte-identical.
        key_journey: list[tuple[int, str]]
        if PERIODIC_USE_MELODY_CORE:
            return_bar: int = midpoint + 1 + (total_bars - midpoint) // 2
            key_journey = [
                (1, home_key),
                (midpoint - 1, dom_key),
                (midpoint + 1, dom_key),
                (return_bar, home_key),
            ]
        else:
            key_journey = [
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
        for c in cadences:
            if c.slot == CADENCE_SLOT_FINAL:
                assert c.bars in _FINAL_CADENCE_SPANS, (
                    f"the binary dance's FINAL close must span "
                    f"{sorted(_FINAL_CADENCE_SPANS)} bars (finale/piana 2, grande "
                    f"3); got {c.bars} ({c.template})"
                )
            else:
                assert c.bars == _CADENCE_BARS, (
                    f"the binary dance's medial {c.slot} close must be a 2-bar "
                    f"full cadence; got {c.bars} ({c.template})"
                )
        return key_journey, cadences

    def _plan_circle_of_fifths_spine(
        self,
        *,
        brief: ResolvedBrief,
        total_bars: int,
        arc: DramaturgicArc,
        scoring: Scoring,
        metre: tuple[int, int],
        templates_path: Path,
        inversion_interval: int,
        cadence_rng: "RngSource",
    ) -> tuple[list[tuple[int, str]], list[CadenceSpec]]:
        # The modulating spine: the gait tune spins out of the tonic DOWN the
        # circle of fifths (each area a fifth below the last), reaches the
        # furthest flat area, then returns home. ONE structural cadence only --
        # the final PAC in the tonic (the operator's no-interior-cadences flow,
        # 2026-07-06): there is no medial dominant close, so the piece modulates
        # continuously. The gait renderer keys every bar to the grid's local key,
        # so the multi-key journey alone transposes the tune -- no renderer change.
        home_key: str = brief.home_key
        areas: list[str] = _circle_of_fifths_areas(
            home_key=home_key, out_steps=PERIODIC_CIRCLE_OUT_STEPS,
        )
        key_journey: list[tuple[int, str]] = _circle_of_fifths_anchors(
            areas=areas, total_bars=total_bars,
        )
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
        assert cadences[0].bars in _FINAL_CADENCE_SPANS, (
            f"the circle-of-fifths dance's FINAL close must span "
            f"{sorted(_FINAL_CADENCE_SPANS)} bars (finale/piana 2, grande 3); got "
            f"{cadences[0].bars} ({cadences[0].template})"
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
        if PERIODIC_USE_MELODY_CORE:
            # The melody core's one seeded choice -- the opening head gesture --
            # is drawn HERE in the planner (A005: the RNG stays out of the
            # executor) and carried to render_melody_core on the GaitVariant.
            # Gated by the constant so the OFF path draws nothing extra off
            # content_rng and stays byte-identical (these draws come AFTER every
            # legacy variant draw, so the legacy stream is untouched).
            from figuration.melody_core.melody_head import choose_head
            from figuration.melody_core.melody_skeleton import (
                head_reach,
                melody_register_band,
                plan_register_trajectory,
            )
            head = choose_head(
                brief=brief, span_bars=total_bars,
                bl=bar_length(metre=brief.metre), rng=content_rng,
            )
            # The phrase contour shape + register placement, drawn here in the
            # planner (A005): two seeds trace different overall shapes (rise-fall vs
            # rising vs falling vs valley) at different heights. The PLANNER then
            # lays down each bar's register target UP FRONT, tracing this global
            # contour across the whole piece (operator: the per-bar register base
            # must be set by the planner to the global contour), so the executor
            # never re-pins the line to a fixed centre.
            contour: str = content_rng.choice(GAIT_CONTOURS)
            register_offset: int = content_rng.choice(GAIT_REGISTER_OFFSETS)
            density: int = content_rng.choice(GAIT_DENSITY_CHOICES)
            # The melody rides the span's ROLE lead; the bass is a REGISTER seat and
            # comes from the layout, not from the lead's complement (#0156).
            lead_voice: int = figurations[0].lead_voice
            mel_inst = scoring.assignments[lead_voice]
            bass_inst = scoring.assignments[
                voice_layout.from_scoring(scoring=scoring).bass]
            head_up, head_down = head_reach(intervals=head.intervals)
            mel_lo, mel_hi = melody_register_band(
                sounding_low=mel_inst.sounding_low,
                sounding_high=mel_inst.sounding_high,
                head_up=head_up, head_down=head_down,
            )
            register_targets: tuple[int, ...] = plan_register_trajectory(
                contour=contour, register_offset=register_offset, n=total_bars,
                lo=mel_lo, hi=mel_hi,
            )
            bass_targets: tuple[int, ...] = plan_register_trajectory(
                contour=contour, register_offset=register_offset, n=total_bars,
                lo=bass_inst.planning_low(), hi=bass_inst.planning_high(),
            )
            variant = replace(
                variant, head_name=head.name,
                head_intervals=head.intervals, head_durations=head.durations,
                contour=contour, register_offset=register_offset,
                register_targets=register_targets, bass_targets=bass_targets,
                density=density,
            )
        # The fixed drone pedal (the Rameau musette bass_drone idiom): computed
        # ONCE from the HOME key so every gait bar of every span re-strikes the
        # SAME home-tonic pitch (a bagpipe drone) under the moving harmony, not the
        # per-bar chord root. None when the genre declares no drone (byte-identical).
        drone_pitch: int | None = _drone_pitch(brief=brief, scoring=scoring)
        figurations = [
            replace(
                fg,
                gait_variant=variant,
                # The grammar walks the interior now (campaign step 3). `cycle` -- one of
                # GAIT_PROGRESSION_CYCLES drawn per piece -- was the minuet's harmonic-variety
                # lever; the walk varies by seed on its own AND varies within the piece, which
                # a per-piece cycle never could. The endpoint contract is unchanged.
                progression=plan_figuration_progression(
                    span_bars=fg.bars, cycle=cycle, rng=content_rng, key=brief.home_key,
                ),
                drone_pitch=drone_pitch,
            )
            for fg in figurations
        ]
        if _is_arioso(brief):
            # The cantabile-arioso surface (arioso_prelude.md): overlay the subject-
            # generator head cell, the singing/bass register trajectories, the per-bar
            # rhythm-class schedule and the slow lingering cycle onto every span. Drawn
            # here (A005), consuming content_rng AFTER the legacy variant/cycle draws so
            # the dance stream is untouched.
            assert pair is not None, (
                "the arioso idiom needs a subject pair -- PeriodicModel.generate_pair "
                "draws it when idiom == 'arioso'; a None pair means the seam did not run"
            )
            figurations = draw_arioso_spans(
                figurations=figurations, pair=pair, scoring=scoring,
                total_bars=total_bars, content_rng=content_rng,
                # A surface sub-genre with a non-cantabile rhythm (the siciliano's dotted_compound)
                # owns its own cell lengths, so the pitch deployment must melisma-adapt per bar (S7.3).
                uniform_melisma=(brief.surface is not None and brief.surface.rhythm != "cantabile"),
            )
        if PERIODIC_USE_MELODY_CORE:
            # Stage 2: every span after the first is a DEVELOPMENT (the binary's
            # second half / a return), so the melody core differentiates it from
            # the opening half (head onto the dominant, higher climax) instead of
            # rendering it verbatim. Gated -> the OFF path is byte-identical.
            first_bar: int = min(fg.start_bar for fg in figurations)
            figurations = [
                replace(fg, melody_develops=fg.start_bar != first_bar)
                for fg in figurations
            ]
        if PERIODIC_USE_FORTSPINNUNG and not PERIODIC_CIRCLE_OF_FIFTHS:
            # Fortspinnung development treatment (I1, component_refactor_plan.md
            # Part B): mark the binary second-half body span as the DEVELOPMENT.
            # render_body renders it with render_gait_development -- the gait
            # melody spun down in sequence over a soft-cost solver-voiced
            # counterpoint, in the DANCE's own rhythm. A SURFACE relation, not a
            # composition_model (genre_pluralism.md S6): the binary spine and its
            # I->V || V->I time-governor are untouched; the spans still tile
            # exactly as before (the span is not carved -- only rendered
            # differently), so the invariants and the harmonic grid are unchanged.
            # Deterministic (no extra content_rng draw), so the OFF path stays
            # byte-identical (the minuet_C_42 guard pins it); Part B is ear-gated,
            # not guard-gated.
            figurations = _mark_development_span(
                figurations=figurations, total_bars=total_bars,
            )
        if PERIODIC_CIRCLE_OF_FIFTHS or _is_arioso(brief):
            # The continuous, modulating contract (one final PAC home, a journey
            # that actually travels the circle) -- the binary set would reject it.
            # The arioso rides this same continuous contract (arioso_prelude.md).
            validate_periodic_continuous_invariants(
                figurations=figurations, cadences=cadences, total_bars=total_bars,
                home_key=brief.home_key, key_journey=key_journey,
            )
        else:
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
            tracer=tracer,
            # Circle mode gives each modulation a subtle V -> I arrival (operator
            # 2026-07-08); the binary dance leaves the seams untouched. The arioso
            # takes the same tonicised seams for its slow chromatic colour.
            tonicise_key_seams=PERIODIC_CIRCLE_OF_FIFTHS or _is_arioso(brief),
        )
        return PlanSpans(
            entries=[],
            episodes=[],
            figurations=figurations,
            harmonic_grid=harmonic_grid,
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
        # every non-cadence bar), now realised as a tune, not a figure.
        notes: list[Note] = []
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
                # producers; the continuo companion consumes it.
                surface_notes: list[Note] = render_surface(
                    recipe=brief.surface, spec=fg, scoring=scoring, bar_length=bar_length,
                    metre=brief.metre, harmonic_grid=plan.harmonic_grid, tracer=tracer, placed=notes,
                )
                notes.extend(surface_notes)
                tracer.trace_render_span(spec=fg, notes=surface_notes, plan=plan)
                continue
            if _is_arioso(brief):
                # The cantabile-arioso surface (arioso_prelude.md): a singing line
                # (subject-generator head over sustained/melisma/sigh rhythm) over a
                # pulsing triad accompaniment, on the circle-of-fifths spine. Lazy
                # import so the OFF path warms no arioso machinery and stays
                # byte-identical.
                from figuration.arioso_renderer import render_arioso
                gait_notes: list[Note] = render_arioso(
                    spec=fg, scoring=scoring, bar_length=bar_length,
                    metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                    tracer=tracer,
                )
            elif (
                PERIODIC_USE_FORTSPINNUNG and fg.melody_develops
                and not PERIODIC_CIRCLE_OF_FIFTHS
            ):
                # I1: the marked second-half body span is DEVELOPED -- the gait
                # melody spun down in sequence over a soft-cost solver-voiced
                # counterpoint, in the dance's own rhythm (render_gait_development).
                # Gated so the OFF corpus is byte-identical; ear-gated, not guarded.
                gait_notes = render_gait_development(
                    spec=fg, scoring=scoring, bar_length=bar_length,
                    metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                    tracer=tracer,
                )
            elif PERIODIC_USE_MELODY_CORE and not PERIODIC_CIRCLE_OF_FIFTHS:
                # The new goal-directed, head-seeded melody core (lazy import so
                # the OFF path warms no gesture/YAML machinery and stays
                # byte-identical). Same signature/return as render_gait.
                from figuration.melody_core.melody_core import render_melody_core
                gait_notes = render_melody_core(
                    spec=fg, scoring=scoring, bar_length=bar_length,
                    metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                    tracer=tracer,
                )
            else:
                gait_notes = render_gait(
                    spec=fg, scoring=scoring, bar_length=bar_length,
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
