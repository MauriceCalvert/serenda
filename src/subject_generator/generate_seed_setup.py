"""The per-seed raw-generation drivers: compass/span budget, per-seed setup
(``_prepare_seed``), and the seed/raw loops (``_generate_single_seed``,
``_generate_raw``).

Split out of ``subject_generator.generate`` (M008). Builds the frozen
``_SeedContext`` the candidate cascade reads and drives the continuation search
through ``_try_candidate`` (in ``generate_candidate_assembly``). None of these
carry monkeypatched module state; the facade's ``_attempt_pair`` wraps
``_generate_raw`` with the D013/R015 statement walk and re-imports the span
helpers.

Logging stays on the original ``subject_generator.generate`` logger name so the
split moves no diagnostic record to a new logger.
"""

import logging
import random
from fractions import Fraction

from common.domain import (
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)
from theory.sg_constants import (
    ASCENDING_BONUS,
    FIGURE_WEIGHT,
    LEAP_BONUS,
    LINE_SPAN_EXCESS_PENALTY,
    LINE_SPAN_SOFT_TARGET,
    SPAN_BONUS,
    SPAN_EXCESS_PENALTY,
    SPAN_SOFT_LIMIT,
    STEPWISE_WEIGHT,
    SUBJECT_MAX_SPAN_DIATONIC,
)
from subject_generator.continuation import (
    _semitones_to_diatonic_leap,
    search_continuations,
)
from theory.gestures import gesture_seeds
from theory.harmony import (
    line_seats_in_compass,
    max_diatonic_span_for_semitones,
)
from subject_generator.kopfmotiv import search_kopfmotiv
from theory.sg_constants import GESTURE_POOL_BIAS
from subject_generator.layer1_harmony import build_harmonic_skeleton
from theory.metre import bar_length
from subject_generator.solver import ObjectiveWeights
from theory.rhythm_km_templates import enumerate_km_rhythm_patterns

from subject_generator.generate_seed_context import _SeedContext
from subject_generator.generate_candidate_assembly import _try_candidate


# The pipeline logs on the facade's logger name so the split does not move any
# record to a new logger (a caplog test pins the facade logger by name).
_LOGGER_NAME: str = "subject_generator.generate"
_logger: logging.Logger = logging.getLogger(_LOGGER_NAME)

KADENZ_CLOSING_DEGREES_MAJOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MINOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MODULATING: frozenset[int] = frozenset({1})


def _compass_span_budget(brief: ResolvedBrief) -> int | None:
    """The diatonic-span budget the SCORED instrumentation impose on the subject line,
    or None when no scoring narrows it (a keyboard, whose single wide body
    never binds the span).

    #0098 / R014 / A006: a consort voice rides a narrow monophonic instrument
    (a recorder spans ~23 semitones). The line-span constants are calibrated
    for the keyboard's wide union and let a subject span past a recorder's
    compass at every octave -- a range the instrumentation cannot play. When the natural
    subject genuinely cannot be octave-seated in the narrowest scored voice,
    the fallback re-span pass binds the span budget to that voice's compass so
    the generator emits a narrower, seatable subject. Reached through the
    instrument data (A006: `brief.instrumentation` -> the YAML range -> the guaranteed
    diatonic span). Returns None for the keyboard (instrumentation is None), which never
    re-spans (its single body seats anything the constants admit)."""
    if brief.instrumentation is None:
        return None
    from playability.playability import tightest_voice_compass
    return max_diatonic_span_for_semitones(
        compass_semitones=tightest_voice_compass(instrumentation=brief.instrumentation),
    )


def _clamp_to_budget(constant: int, brief: ResolvedBrief, clamp_span: bool) -> int:
    """The span constant, tightened to the scored-instrumentation compass budget ONLY on
    the fallback re-span pass (`clamp_span=True`); otherwise the constant
    unchanged (#0098).

    Least intervention (the held first attempt's regression fix): the natural
    pass (`clamp_span=False`) is byte-identical to the keyboard for every
    instrumentation, so a consort subject that already seats in the recorder (seed 42)
    is generated EXACTLY as before -- no soft target, no hard cap pulls it
    narrower and squeezes the voices into parallels. The clamp engages only
    when `generate` has proven the natural pair does not seat, and then only
    tightens (`min(constant, budget)`)."""
    if not clamp_span:
        return constant
    budget: int | None = _compass_span_budget(brief=brief)
    assert budget is not None, (
        "clamp_span=True with no compass budget (instrumentation is None); the re-span "
        "pass must only run for scored instrumentation -- fix the caller in `generate`"
    )
    return min(constant, budget)


def _pair_seats_in_instrumentation(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> bool:
    """Does the natural pair's subject octave-seat in every scored consort
    voice in the HOME key (#0098)? True for the keyboard (no scored compass
    binds it) and for a consort subject that already fits the recorder (e.g.
    seed 42); False only when the subject is genuinely wider than, or
    grid-straddles, a voice's compass in the exposition key -- the case that
    needs the fallback re-span.

    The exposition states the subject and its octave answer in the HOME key
    across the voices, so the home key is the binding seat test: a subject that
    seats there seats both itself and its octave answer (`line_seats_in_compass`
    tries every integer-octave placement). The later journey-key restatements
    are octave-seated by the register selection (#0079) per voice -- that
    placement, not the subject's home-key span, owns their seating -- so the
    home-key test is the faithful generator-side signal. Seeds 42/13 (the
    in-compass subjects, 0 range in the composed piece) seat here; seeds 7/256
    (genuinely too wide) do not, in the home key, in every voice."""
    if brief.instrumentation is None:
        return True
    from playability.playability import voice_compasses
    compasses: list[tuple[int, int]] = voice_compasses(instrumentation=brief.instrumentation)
    return all(
        line_seats_in_compass(
            degrees=pair.subject_degrees,
            pitch_levels=pair.subject_pitch_levels,
            home_key=brief.home_key,
            opening_degree=pair.subject_degrees[0],
            compass=compass,
        )
        for compass in compasses
    )


def _generate_raw(
    brief: ResolvedBrief,
    clamp_span: bool = False,
) -> GeneratedSubjectPair:
    """Orchestrate the full CP-SAT subject generation pipeline.

    Returns the first subject that passes the INTERNAL gates (the
    attack-sampled PR-011/012 pair gate among them). The public
    `generate` wraps this with the D013/R015 common-offset statement
    walk (v1_3_plan item 11, ruling B) -- call that, not this.

    `clamp_span` (#0098): the fallback re-span pass. Default False is the
    natural, master-identical generation; True tightens the span budget to the
    scored consort compass (only when `generate` proved the natural pair does
    not seat in the recorder).
    """
    base_rng: random.Random = random.Random(brief.seed)
    # One derived seed per raw generation: a single burned draw off base_rng,
    # preserving the seed stream. The former SEED_COUNT multi-seed pooling was
    # retired (it always ran a single iteration); inlined by the knob diet
    # 2026-07-21, byte-identical (the one randint draw is unchanged).
    seed: int = base_rng.randint(0, 2**31 - 1)
    _logger.info("--- generating raw subject (seed=%d) ---", seed)
    result: GeneratedSubjectPair | None = _generate_single_seed(
        brief=brief,
        seed=seed,
        clamp_span=clamp_span,
    )
    if result is not None:
        z: SubjectZones = result.zones
        km_deg: list[int] = result.subject_degrees[:z.kopfmotiv_end]
        fort_deg: list[int] = result.subject_degrees[z.kopfmotiv_end:z.fortspinnung_end]
        kad_deg: list[int] = result.subject_degrees[z.fortspinnung_end:z.kadenz_end]
        _logger.info(
            "  subject: km=%s fort=%s kad=%s dur=%s cs1_transform=%s",
            tuple(km_deg), fort_deg, kad_deg,
            [float(d) for d in result.subject_durations],
            result.cs1_transform,
        )
        return result

    assert False, (
        f"No subject survived (seed={seed}). "
        "All (Kopfmotiv, rhythm) combinations were INFEASIBLE or failed "
        "the pair quality gate. "
        "Try a different archetype, affect, or relax stretto requirements."
    )


def _seed_objective_weights(
    brief: ResolvedBrief,
    clamp_span: bool,
) -> ObjectiveWeights:
    """The shared Phase-3 objective weights for a seed (extracted from
    `_prepare_seed`, byte-identical): span/leap/figure rewards plus the
    line-span soft target, which the fallback re-span pass (#0098) tightens
    to the consort compass and the natural pass leaves at the constant."""
    span_bonus: int = SPAN_BONUS if brief.genre != "invention" else 0
    # Leap diet (v1_4 M2, OD-2): the affect's step_bias scales the
    # subject's stepwise reward, so Klage (0.60) walks more than
    # Freude. STEPWISE_WEIGHT = 0 is the frozen v8 objective.
    subject_stepwise_bonus: int = round(
        STEPWISE_WEIGHT * brief.interval_vocabulary.step_bias
    )
    # #0098: on the natural pass the soft line-span target is the unchanged
    # constant (in-compass generation byte-identical); on the fallback re-span
    # pass it tightens toward the recorder compass so the solve prefers a line
    # that fits. The hard span cap (the binding lever) clamps in step with it.
    soft_target: int = _clamp_to_budget(
        constant=LINE_SPAN_SOFT_TARGET, brief=brief, clamp_span=clamp_span,
    )
    return ObjectiveWeights(
        figure_weight=FIGURE_WEIGHT,
        ascending_bonus=ASCENDING_BONUS,
        span_bonus=span_bonus,
        leap_bonus=LEAP_BONUS,
        span_excess_penalty=SPAN_EXCESS_PENALTY,
        span_soft_limit=SPAN_SOFT_LIMIT,
        stepwise_bonus=subject_stepwise_bonus,
        # #0027 Move 4: the subject continuation solve carries the line-span
        # texture cost (the subject line is the wider voice; its span drove
        # the old hard reject). The CS solve carries it too (countersubject).
        line_span_excess_penalty=LINE_SPAN_EXCESS_PENALTY,
        # #0098: the soft line-span target is NOT bound to the consort compass.
        # A soft target tighter than the constant reshapes a subject that
        # already seats in the recorder (e.g. seed 42), squeezing the consort
        # voices into parallel perfects (the held first attempt's regression).
        # Least intervention: in-compass generation is identical to the
        # keyboard's; the compass binds only the HARD span budget on the
        # fallback re-span pass (see `generate`, `clamp_to_budget`), which fires
        # only for a subject the natural pass leaves genuinely off the
        # instrument.
        line_span_soft_target=soft_target,
    )


def _prepare_seed(
    brief: ResolvedBrief,
    seed: int,
    clamp_span: bool,
    keep_all_kopfmotivs: bool = False,
    harmonic_slots_override: list[str] | None = None,
) -> _SeedContext | None:
    """Run the per-seed setup (harmonic skeleton -> km-rhythm -> gesture
    seeds -> kopfmotiv search -> shared objective-weights). Returns the
    frozen `_SeedContext` the candidate loop reads, or None when no
    kopfmotiv rhythm pattern or candidate survives (the seed is dead).

    keep_all_kopfmotivs: forward the exhaustive-sweep flag to
    search_kopfmotiv (the FULL ranked head pool instead of the top-K
    rhythm-pool selection). Default False is byte-identical for every
    production caller.

    harmonic_slots_override: pin the Phase-0 skeleton instead of drawing it
    (the exhaustive skeleton-enumeration sweep, subject_dcp_search). Default
    None draws exactly as before -- the rng consumption of the default path
    is untouched, so every production caller is byte-identical."""
    rng: random.Random = random.Random(seed)
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = brief.subject_length_bars
    _logger.debug("length_bars=%d, bar_length=%s", length_bars, bl)

    total_dur: Fraction = bl * length_bars

    # Phase 0: Harmonic skeleton (drawn, or pinned by the exhaustive sweep).
    harmonic_slots: list[str] = (
        list(harmonic_slots_override) if harmonic_slots_override is not None
        else build_harmonic_skeleton(brief=brief, length_bars=length_bars, rng=rng)
    )
    _logger.debug("harmonic_slots=%s", harmonic_slots)

    # Phase 1: Kopfmotiv rhythm enumeration.
    km_patterns: list[list[Fraction]] = enumerate_km_rhythm_patterns(
        total_dur=total_dur,
        length_bars=length_bars,
        bl=bl,
        rhythmic_archetype=brief.rhythmic_archetype,
    )
    _logger.debug("kopfmotiv rhythm patterns: %d", len(km_patterns))
    if len(km_patterns) == 0:
        _logger.warning("No Kopfmotiv rhythm patterns for seed %d", seed)
        return None
    # Phase S S1 (v1_5 OD-A route c, wire-but-zeroed): at the default
    # bias 0 the gesture path is NOT instantiated -- no rng draws, no
    # pool change, byte-identical v8. A non-zero bias admits the
    # head-gesture vocabulary as candidate seeds through the same
    # gates.
    # #0101: a pinned `chromatic` archetype is NOT expressible by the diatonic
    # enumerator (no semitones), so it is honoured by turning the dormant
    # head-gesture path ON and letting the kopfmotiv archetype steer pull the
    # chromatic-tagged seeds forward. This fires only on the pin, so the
    # unpinned corpus stays byte-identical (A005); the bias stays 0, so the
    # seeds enter the pool but the gesture-congruence steer is inert.
    want_gesture_path: bool = GESTURE_POOL_BIAS != 0 or (
        brief.archetype_pinned and brief.archetype == "chromatic"
    )
    seeds_for_search = None
    if want_gesture_path:
        seeds_for_search = gesture_seeds(
            brief=brief, total_dur=total_dur, length_bars=length_bars,
            bl=bl, rng=rng,
        )
    kopfmotiv_candidates = search_kopfmotiv(
        brief=brief,
        harmonic_slots=harmonic_slots,
        rhythm_patterns=km_patterns,
        rng=rng,
        gesture_seeds=seeds_for_search,
        gesture_bias=GESTURE_POOL_BIAS,
        keep_all=keep_all_kopfmotivs,
    )
    if len(kopfmotiv_candidates) == 0:
        _logger.warning("No valid Kopfmotiv candidates for seed %d", seed)
        return None
    _logger.debug("kopfmotiv candidates: %d", len(kopfmotiv_candidates))
    for i, km in enumerate(kopfmotiv_candidates):
        _logger.debug("  [%d] deg=%s dur=%s score=%.4f",
                       i, km.degrees, [float(d) for d in km.durations],
                       km.score)

    # Shared setup for Phase 3.
    objective_weights: ObjectiveWeights = _seed_objective_weights(
        brief=brief, clamp_span=clamp_span,
    )
    closing_degrees: frozenset[int] = (
        KADENZ_CLOSING_DEGREES_MODULATING if brief.subject_modulates
        else KADENZ_CLOSING_DEGREES_MAJOR if brief.mode == "major"
        else KADENZ_CLOSING_DEGREES_MINOR
    )
    max_leap_diatonic: int = _semitones_to_diatonic_leap(
        max_leap_semitones=brief.interval_vocabulary.max_leap_semitones,
    )
    return _SeedContext(
        rng=rng,
        bl=bl,
        total_dur=total_dur,
        harmonic_slots=harmonic_slots,
        objective_weights=objective_weights,
        closing_degrees=closing_degrees,
        max_leap_diatonic=max_leap_diatonic,
        kopfmotiv_candidates=kopfmotiv_candidates,
        clamp_span=clamp_span,
    )


def _generate_single_seed(
    brief: ResolvedBrief,
    seed: int,
    clamp_span: bool,
) -> GeneratedSubjectPair | None:
    """Run the full pipeline for one seed.

    Returns the first subject that passes all downstream gates, or None.
    """
    ctx: _SeedContext | None = _prepare_seed(
        brief=brief, seed=seed, clamp_span=clamp_span,
    )
    if ctx is None:
        return None

    # Phase 3+: Continuation search interleaved with CS/answer/cell-table
    # processing.  The generator yields candidates in score-ranked order;
    # we return the first subject that passes all downstream gates.
    for cand in search_continuations(
        kopfmotiv_candidates=ctx.kopfmotiv_candidates,
        brief=brief,
        harmonic_slots=ctx.harmonic_slots,
        rng=ctx.rng,
        objective_weights=ctx.objective_weights,
        closing_degrees=ctx.closing_degrees,
        max_leap_diatonic=ctx.max_leap_diatonic,
        # #0098: the HARD per-voice span cap is the binding lever. On the
        # natural pass it is SUBJECT_MAX_SPAN_DIATONIC (byte-identical); on the
        # fallback re-span pass it tightens to the scored consort compass
        # (R014: range is hard, prevented at generation, D010) so a subject the
        # recorder cannot seat is regenerated narrower.
        max_span_diatonic=_clamp_to_budget(
            constant=SUBJECT_MAX_SPAN_DIATONIC, brief=brief,
            clamp_span=ctx.clamp_span,
        ),
        total_dur=ctx.total_dur,
    ):
        result: GeneratedSubjectPair | None = _try_candidate(
            cand=cand,
            ctx=ctx,
            brief=brief,
            seed=seed,
        )
        if result is not None:
            return result

    _logger.info("Seed %d: no subjects survived", seed)
    return None
