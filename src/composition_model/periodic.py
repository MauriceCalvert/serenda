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
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    GaitVariant,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    PairedSkeleton,
    ResolvedBrief,
    Scoring,
)
from cadence.cadence_policy import CadencePolicy, load_policy
from common.constants import (
    CADENCE_POLICY_PATH,
    CADENCE_SLOT_DOUBLE_BAR,
    CADENCE_SLOT_FINAL,
    GAIT_CONTOURS,
    GAIT_DENSITY_CHOICES,
    GAIT_PEAK_FRACTION_CHOICES,
    GAIT_PEAK_STEPS_CHOICES,
    GAIT_PROGRESSION_CYCLES,
    GAIT_REGISTER_OFFSETS,
    GAIT_VARIANT_RANK_SPACE,
    PERIODIC_USE_FORTSPINNUNG,
    PERIODIC_USE_MELODY_CORE,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.figuration import _figuration_spans
from episode.episode_planner import plan_development_episode
from figuration.gait_renderer import render_gait
from planner import arc_planner, cadence_planner
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import dominant
from planner.plan_invariants import validate_periodic_invariants
from planner.progression_planner import plan_figuration_progression
from rng import RngSource
from theory.harmony import compute_pitch_levels, wrap_degree
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

# A binary dance's medial DOUBLE-BAR close is a 2-bar full cadence; the FINAL
# close may be 2 bars (finale/piana) or the 3-bar grande (template-driven span,
# cadence_notes.md P3). The span-aware section layout (_figuration_spans) fills
# the body around whatever the cadences consume, so a 3-bar final just shortens
# the second-half body run.
_CADENCE_BARS: int = 2
_FINAL_CADENCE_SPANS: frozenset[int] = frozenset({2, 3})

# --- Fortspinnung development treatment (I1, PERIODIC_USE_FORTSPINNUNG) --------
# A development span must be at least this long to host a real spun-out
# sequence; a shorter second-half body simply restates (no development).
_FORTSPINNUNG_MIN_SPAN_BARS: int = 2
# A metre needs at least this many beats per bar for the one-note-per-beat
# development cell -- every dance metre qualifies; the guard skips a degenerate
# 1-beat metre rather than build a single-note (invalid) cell.
_FORTSPINNUNG_MIN_BEATS: int = 2
# The cell opens on a chord tone of the tonic (I): degree 1, 3 or 5.
_FORTSPINNUNG_START_DEGREES: tuple[int, ...] = (1, 3, 5)
# Seeded upper-voice contours: the diatonic step BETWEEN successive notes,
# each step <= a third so compute_pitch_levels reads it as written (a wider
# leap would be inverted to its shortest-path complement). Tiled to the bar's
# beat count, so the same shapes serve any dance metre.
_FORTSPINNUNG_CONTOURS: tuple[tuple[int, ...], ...] = (
    (1, 1, 1, 1, 1),        # ascending run
    (-1, -1, -1, -1, -1),   # descending run
    (1, 1, -1, 1, 1),       # arch-leaning
    (2, -1, 2, -1, 2),      # broken-third figure
    (1, -1, 1, -1, 1),      # neighbour oscillation
)
# The slower two-note bass moves a seeded diatonic step off the tonic root.
_FORTSPINNUNG_BASS_MOVES: tuple[int, ...] = (1, -1, 2, -2)
# The per-repetition diatonic transposition of the sequence -- a DESCENDING
# spin (the archetypal Fortspinnung), by a step or a third. The harmonic grid
# follows it (harmonic_planner._episode_bar_proto roots each repetition at
# wrap_degree(1 + transposition * rep)), so the melodic and harmonic sequences
# move together.
_FORTSPINNUNG_TRANSPOSITIONS: tuple[int, ...] = (-1, -2)


def _development_cell(
    *, metre: tuple[int, int], content_rng: "RngSource",
) -> PairedSkeleton:
    """The two-voice motivic cell the development episode spins out -- the
    periodic model's OWN material (genre_pluralism.md S11 content generator),
    seeded in the planner (A005) so different seeds develop differently, then
    sequenced deterministically by the episode engine (A008 executor stays
    pure).

    One bar long, so it sequences bar-by-bar through the harmonic grid: the
    upper voice is a seeded diatonic contour, one note per beat, off a
    chord-tone of the tonic; the lower voice a slower two-note bass. Degrees
    and pitch levels are kept consistent via compute_pitch_levels (the codebase
    idiom); the >= 2-notes-per-voice / positive-duration / matched-length
    contract the episode renderer requires is asserted here, because the DTO
    itself carries no __post_init__ (defensive: the cell cannot smuggle an
    invalid skeleton past construction)."""
    beat: Fraction = Fraction(1, metre[1])
    beats: int = metre[0]
    assert beats >= _FORTSPINNUNG_MIN_BEATS, (
        f"development cell needs >= {_FORTSPINNUNG_MIN_BEATS} beats/bar, "
        f"got metre {metre}"
    )

    # --- upper voice: one note per beat along a seeded diatonic contour ---
    start_degree: int = content_rng.choice(_FORTSPINNUNG_START_DEGREES)
    contour: tuple[int, ...] = content_rng.choice(_FORTSPINNUNG_CONTOURS)
    upper_degrees: list[int] = [start_degree]
    for i in range(beats - 1):
        step: int = contour[i % len(contour)]
        upper_degrees.append(wrap_degree(upper_degrees[-1] + step))
    upper_durations: tuple[Fraction, ...] = tuple(beat for _ in range(beats))
    upper_pitch_levels: tuple[int, ...] = tuple(
        compute_pitch_levels(degrees=upper_degrees)
    )

    # --- lower voice: a slower two-note bass off the tonic root ---
    bar: Fraction = beat * beats
    lower_move: int = content_rng.choice(_FORTSPINNUNG_BASS_MOVES)
    lower_degrees: list[int] = [1, wrap_degree(1 + lower_move)]
    lower_durations: tuple[Fraction, ...] = (bar / 2, bar / 2)
    lower_pitch_levels: tuple[int, ...] = tuple(
        compute_pitch_levels(degrees=lower_degrees)
    )

    total_duration: Fraction = sum(upper_durations, Fraction(0))

    assert len(upper_degrees) >= 2, (
        f"development cell upper voice needs >= 2 notes, got {len(upper_degrees)}"
    )
    assert len(lower_degrees) >= 2, (
        f"development cell lower voice needs >= 2 notes, got {len(lower_degrees)}"
    )
    assert total_duration > Fraction(0), "development cell total_duration must be > 0"
    assert len(upper_durations) == len(upper_degrees) == len(upper_pitch_levels), (
        "development cell upper tuples must have equal length"
    )
    assert len(lower_durations) == len(lower_degrees) == len(lower_pitch_levels), (
        "development cell lower tuples must have equal length"
    )

    return PairedSkeleton(
        upper_degrees=tuple(upper_degrees),
        upper_durations=upper_durations,
        upper_pitch_levels=upper_pitch_levels,
        lower_degrees=tuple(lower_degrees),
        lower_durations=lower_durations,
        lower_pitch_levels=lower_pitch_levels,
        total_duration=total_duration,
        source="fortspinnung",
        lower_onset_offset=Fraction(0),
    )


def _plan_fortspinnung(
    *,
    figurations: list[FigurationSpec],
    arc: DramaturgicArc,
    scoring: Scoring,
    brief: ResolvedBrief,
    total_bars: int,
    content_rng: "RngSource",
) -> tuple[EpisodeSpec, list[FigurationSpec]] | None:
    """Turn the binary second-half BODY span into a spun-out development
    episode (I1). Returns the episode plus the figuration list with that span
    removed (the episode now owns those bars), or None when the piece has no
    span long enough to develop.

    Returning None is a placement decision, NOT a degraded fallback: a short
    dance simply restates, and the piece is exactly the pre-I1 minuet -- no
    line is rendered worse. All RNG draws are the planner's (A005) and happen
    only after a viable span is found, so the draw count is a deterministic
    function of the geometry."""
    if brief.metre[0] < _FORTSPINNUNG_MIN_BEATS:
        return None
    midpoint: int = total_bars // 2
    # The development belongs to the second half; take the latest body span
    # (largest start_bar) that starts after the midpoint and is long enough to
    # host a real sequence.
    candidates: list[FigurationSpec] = [
        fg for fg in figurations
        if fg.start_bar > midpoint and fg.bars >= _FORTSPINNUNG_MIN_SPAN_BARS
    ]
    if not candidates:
        return None
    dev_span: FigurationSpec = max(candidates, key=lambda f: f.start_bar)

    skeleton: PairedSkeleton = _development_cell(
        metre=brief.metre, content_rng=content_rng,
    )
    transposition: int = content_rng.choice(_FORTSPINNUNG_TRANSPOSITIONS)
    episode: EpisodeSpec = plan_development_episode(
        skeleton=skeleton,
        start_bar=dev_span.start_bar,
        bars=dev_span.bars,
        from_key=dev_span.from_key,
        to_key=dev_span.from_key,
        lead_voice=dev_span.lead_voice,
        transposition_interval=transposition,
        voice_count=brief.voice_count,
        total_bars=total_bars,
        arc=arc,
        scoring=scoring,
        metre=brief.metre,
        scope=brief.scope,
    )
    remaining: list[FigurationSpec] = [fg for fg in figurations if fg is not dev_span]
    return episode, remaining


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
        content_rng: "RngSource",
        tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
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
            lead_voice: int = figurations[0].lead_voice
            mel_inst = scoring.assignments[lead_voice]
            bass_inst = scoring.assignments[1 - lead_voice]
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
        # Fortspinnung development treatment (I1, component_refactor_plan.md
        # Part B): replace the binary second-half BODY span with a spun-out
        # development episode -- the model's own motivic cell sequenced through
        # the harmonic grid by the freed soft-cost CounterpointSolver (rendered
        # by the driver's shared episode loop). A SURFACE relation, not a
        # composition_model (genre_pluralism.md S6): the binary spine and its
        # I->V || V->I time-governor are untouched. Gated so the OFF path draws
        # nothing extra off content_rng and is byte-identical (the minuet_C_42
        # guard pins it); Part B is ear-gated, not guard-gated.
        episodes: list[EpisodeSpec] = []
        if PERIODIC_USE_FORTSPINNUNG:
            developed = _plan_fortspinnung(
                figurations=figurations, arc=arc, scoring=scoring,
                brief=brief, total_bars=total_bars, content_rng=content_rng,
            )
            if developed is not None:
                development_episode, figurations = developed
                episodes = [development_episode]
        validate_periodic_invariants(
            figurations=figurations, cadences=cadences, total_bars=total_bars,
            home_key=brief.home_key, dominant_key=dominant(brief.home_key),
            episodes=tuple(episodes),
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey,
            cadences=cadences,
            entries=[],
            episodes=episodes,
            total_bars=total_bars,
            metre=brief.metre,
            figurations=figurations,
            tracer=tracer,
        )
        return PlanSections(
            entries=[],
            episodes=episodes,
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
        # Probe 2: the metric-gait surface -- a phrased melody over a light
        # bass (gait_renderer), filling each non-cadence span. This is the
        # dance's identity; the spans are the same figuration spans (covering
        # every non-cadence bar), now realised as a tune, not a figure.
        notes: list[Note] = []
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            if PERIODIC_USE_MELODY_CORE:
                # The new goal-directed, head-seeded melody core (lazy import so
                # the OFF path warms no gesture/YAML machinery and stays
                # byte-identical). Same signature/return as render_gait.
                from figuration.melody_core.melody_core import render_melody_core
                gait_notes: list[Note] = render_melody_core(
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
            tracer.trace_render_section(spec=fg, notes=gait_notes, plan=plan)
        return notes

    # --- Seam 3c: performance (A004) -----------------------------------------

    def reprise_bars(self, *, plan: FormalPlan) -> list[tuple[int, int]]:
        # The binary dance is performed ||: A :||: B :|| -- each symmetric half
        # sounded twice. The repeat is what makes the binary form audible by
        # ear (it was the missing fairness ingredient in the first Probe-1
        # render, where an identical figuration surface masked the form).
        midpoint: int = plan.total_bars // 2
        return [(1, midpoint), (midpoint + 1, plan.total_bars)]
