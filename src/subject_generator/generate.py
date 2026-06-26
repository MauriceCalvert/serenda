"""CP-SAT subject generation pipeline — orchestration only."""

import logging
import random
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from fractions import Fraction

from subject_generator.answer_generator import generate_answer
from common.domain import (
    CellTables,
    ContinuationCandidate,
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)
from subject_generator.cell_tables import build_cell_tables
from subject_generator.cells import (
    CellCatalogue,
    build_cell_catalogue,
)
from subject_generator.codetta import generate_codetta
from subject_generator.sg_constants import (
    ASCENDING_BONUS,
    FIGURE_WEIGHT,
    LEAP_BONUS,
    LINE_SPAN_EXCESS_PENALTY,
    LINE_SPAN_SAFETY_CEILING,
    LINE_SPAN_SOFT_TARGET,
    REJECT_CROSSED_MINOR_SECOND,
    SEED_COUNT,
    SPAN_BONUS,
    SPAN_EXCESS_PENALTY,
    SPAN_SOFT_LIMIT,
    SUBJECT_MAX_SPAN_DIATONIC,
    SUBJECT_STEP_WEIGHT,
)
from subject_generator.continuation import (
    _semitones_to_diatonic_leap,
    search_continuations,
)
from subject_generator.countersubject import (
    double_counterpoint_dud_beats,
    generate_countersubject,
)
from subject_generator.gestures import gesture_seeds
from subject_generator.harmony import (
    answer_pitch_levels,
    line_seats_in_compass,
    max_diatonic_span_for_semitones,
)
from subject_generator.kopfmotiv import search_kopfmotiv
from subject_generator.sg_constants import GESTURE_POOL_BIAS
from subject_generator.layer1_harmony import build_harmonic_skeleton
from subject_generator.metre import bar_length, build_onset_list
from subject_generator.objective import (
    KopfmotivCandidate,
    PairQualityScore,
    score_pair_quality,
)
from subject_generator.rhythm_enum import (
    _has_duration_run,
    enumerate_km_rhythm_patterns,
)
from subject_generator.solver import (
    FixedVoice,
    ObjectiveWeights,
)
from subject_generator.zones import compute_zone_boundaries


_logger: logging.Logger = logging.getLogger(__name__)

KADENZ_CLOSING_DEGREES_MAJOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MINOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MODULATING: frozenset[int] = frozenset({1})


def _compass_span_budget(brief: ResolvedBrief) -> int | None:
    """The diatonic-span budget the SCORED forces impose on the subject line,
    or None when no scoring narrows it (a keyboard, whose single wide body
    never binds the span).

    #0098 / R014 / A006: a consort voice rides a narrow monophonic instrument
    (a recorder spans ~23 semitones). The line-span constants are calibrated
    for the keyboard's wide union and let a subject span past a recorder's
    compass at every octave — a range the forces cannot play. When the natural
    subject genuinely cannot be octave-seated in the narrowest scored voice,
    the fallback re-span pass binds the span budget to that voice's compass so
    the generator emits a narrower, seatable subject. Reached through the
    instrument data (A006: `brief.forces` -> the YAML range -> the guaranteed
    diatonic span). Returns None for the keyboard (forces is None), which never
    re-spans (its single body seats anything the constants admit)."""
    if brief.forces is None:
        return None
    from forces.playability import tightest_voice_compass
    return max_diatonic_span_for_semitones(
        compass_semitones=tightest_voice_compass(forces=brief.forces),
    )


def _clamp_to_budget(constant: int, brief: ResolvedBrief, clamp_span: bool) -> int:
    """The span constant, tightened to the scored-forces compass budget ONLY on
    the fallback re-span pass (`clamp_span=True`); otherwise the constant
    unchanged (#0098).

    Least intervention (the held first attempt's regression fix): the natural
    pass (`clamp_span=False`) is byte-identical to the keyboard for every
    forces, so a consort subject that already seats in the recorder (seed 42)
    is generated EXACTLY as before — no soft target, no hard cap pulls it
    narrower and squeezes the voices into parallels. The clamp engages only
    when `generate` has proven the natural pair does not seat, and then only
    tightens (`min(constant, budget)`)."""
    if not clamp_span:
        return constant
    budget: int | None = _compass_span_budget(brief=brief)
    assert budget is not None, (
        "clamp_span=True with no compass budget (forces is None); the re-span "
        "pass must only run for scored forces -- fix the caller in `generate`"
    )
    return min(constant, budget)


def _pair_seats_in_forces(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> bool:
    """Does the natural pair's subject octave-seat in every scored consort
    voice in the HOME key (#0098)? True for the keyboard (no scored compass
    binds it) and for a consort subject that already fits the recorder (e.g.
    seed 42); False only when the subject is genuinely wider than, or
    grid-straddles, a voice's compass in the exposition key — the case that
    needs the fallback re-span.

    The exposition states the subject and its octave answer in the HOME key
    across the voices, so the home key is the binding seat test: a subject that
    seats there seats both itself and its octave answer (`line_seats_in_compass`
    tries every integer-octave placement). The later journey-key restatements
    are octave-seated by the register selection (#0079) per voice — that
    placement, not the subject's home-key span, owns their seating — so the
    home-key test is the faithful generator-side signal. Seeds 42/13 (the
    in-compass subjects, 0 range in the composed piece) seat here; seeds 7/256
    (genuinely too wide) do not, in the home key, in every voice."""
    if brief.forces is None:
        return True
    from forces.playability import voice_compasses
    compasses: list[tuple[int, int]] = voice_compasses(forces=brief.forces)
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


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def _generate_raw(
    brief: ResolvedBrief,
    clamp_span: bool = False,
) -> GeneratedSubjectPair:
    """Orchestrate the full CP-SAT subject generation pipeline.

    Returns the first subject that passes the INTERNAL gates (the
    attack-sampled PR-011/012 pair gate among them). The public
    `generate` wraps this with the D013/R015 common-offset statement
    walk (v1_3_plan item 11, ruling B) — call that, not this.

    `clamp_span` (#0098): the fallback re-span pass. Default False is the
    natural, master-identical generation; True tightens the span budget to the
    scored consort compass (only when `generate` proved the natural pair does
    not seat in the recorder).
    """
    base_rng: random.Random = random.Random(brief.seed)
    derived_seeds: list[int] = [
        base_rng.randint(0, 2**31 - 1) for _ in range(SEED_COUNT)
    ]

    for seed_idx, seed in enumerate(derived_seeds):
        _logger.info("--- Seed %d/%d (seed=%d) ---", seed_idx + 1, SEED_COUNT, seed)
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
        f"No subjects survived across {SEED_COUNT} seeds. "
        "All (Kopfmotiv, rhythm) combinations were INFEASIBLE or failed "
        "the pair quality gate. "
        "Try a different archetype, affect, or relax stretto requirements."
    )


# ---------------------------------------------------------------------------
# Single-seed pipeline
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class _SeedContext:
    """Per-seed setup the candidate loop reads (Phase 0-3 shared state).

    Frozen: every field is an immutable binding. `rng` is the one mutable
    object reference -- the shared `random.Random` threaded through the
    continuation search, the CS solves and the codetta draw; the loop and
    its helpers advance it in place, so it is carried by reference, not
    snapshotted. Holding the reference does not mutate the context.
    """
    rng: random.Random
    bl: Fraction
    total_dur: Fraction
    harmonic_slots: list[str]
    objective_weights: ObjectiveWeights
    closing_degrees: frozenset[int]
    max_leap_diatonic: int
    kopfmotiv_candidates: list[KopfmotivCandidate]
    clamp_span: bool


def _prepare_seed(
    brief: ResolvedBrief,
    seed: int,
    clamp_span: bool,
) -> _SeedContext | None:
    """Run the per-seed setup (harmonic skeleton -> km-rhythm -> gesture
    seeds -> kopfmotiv search -> shared objective-weights). Returns the
    frozen `_SeedContext` the candidate loop reads, or None when no
    kopfmotiv rhythm pattern or candidate survives (the seed is dead)."""
    rng: random.Random = random.Random(seed)
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = brief.subject_length_bars
    _logger.debug("length_bars=%d, bar_length=%s", length_bars, bl)

    total_dur: Fraction = bl * length_bars

    # Phase 0: Harmonic skeleton.
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief,
        length_bars=length_bars,
        rng=rng,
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
    # bias 0 the gesture path is NOT instantiated — no rng draws, no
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
    span_bonus: int = SPAN_BONUS if brief.genre != "invention" else 0
    # Leap diet (v1_4 M2, OD-2): the affect's step_bias scales the
    # subject's stepwise reward, so Klage (0.60) walks more than
    # Freude. SUBJECT_STEP_WEIGHT = 0 is the frozen v8 objective.
    subject_stepwise_bonus: int = round(
        SUBJECT_STEP_WEIGHT * brief.interval_vocabulary.step_bias
    )
    # #0098: on the natural pass the soft line-span target is the unchanged
    # constant (in-compass generation byte-identical); on the fallback re-span
    # pass it tightens toward the recorder compass so the solve prefers a line
    # that fits. The hard span cap (the binding lever) clamps in step with it.
    soft_target: int = _clamp_to_budget(
        constant=LINE_SPAN_SOFT_TARGET, brief=brief, clamp_span=clamp_span,
    )
    objective_weights: ObjectiveWeights = ObjectiveWeights(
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


def _try_candidate(
    cand: ContinuationCandidate,
    ctx: _SeedContext,
    brief: ResolvedBrief,
    seed: int,
) -> GeneratedSubjectPair | None:
    """Run the per-candidate accept/reject cascade for one continuation
    candidate (answer -> #0056 dud filter -> CS1 -> cell catalogue ->
    pair-quality gate -> CS2 -> codetta -> genre/episode gates).

    Returns the assembled pair when the candidate clears every gate, or
    None to REJECT it (the loop then advances to the next candidate -- the
    natural early-return shape of the former `continue`s). Inter-stage
    state (the answer the dud filter and pair gate read, CS1's output the
    CS2 solve and every catalogue rebuild consume) is threaded through
    locals here; nothing shared is mutated. The shared `ctx.rng` is the
    one exception by design -- the CS/codetta draws advance it in place so
    the burned-seed sequence stays byte-identical to the inline loop."""
    harmonic_slots: list[str] = ctx.harmonic_slots
    objective_weights: ObjectiveWeights = ctx.objective_weights
    max_leap_diatonic: int = ctx.max_leap_diatonic
    rng: random.Random = ctx.rng
    bl: Fraction = ctx.bl

    zones: SubjectZones = compute_zone_boundaries(
        km_notes=len(cand.km_degrees),
        fort_notes=len(cand.fort_degrees),
        kad_notes=len(cand.kad_degrees),
    )
    subject_degrees: list[int] = list(cand.km_degrees) + cand.fort_degrees + cand.kad_degrees
    subject_durations: list[Fraction] = (
        list(cand.km_durations) + list(cand.fort_rhythm) + list(cand.kad_rhythm)
    )
    # Reject cross-zone duration runs (individual zones pass but the
    # boundary creates a longer run than MAX_CONSECUTIVE_SAME_DURATION).
    if _has_duration_run(pattern=subject_durations):
        _logger.debug("  REJECTED: cross-zone duration run for subject %s", cand.km_degrees)
        return None
    subject_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
    fixed_subject: FixedVoice = FixedVoice(
        degrees=subject_degrees,
        durations=subject_durations,
        onsets=subject_onsets,
        distance=brief.inversion_distances[0],
        # #0028 ask 1: hand the CS solver the subject's realised
        # pitch-level contour so it couples at the realised surface
        # over the union of common offsets, not the attack-sampled %7
        # approximation -- a gesture head's CS now avoids the parallel
        # at solve time instead of being dropped by the statement walk.
        # GATED to gesture-born subjects: the plain enumerated heads
        # already solve a clean CS via the legacy gates, so leaving
        # them on the degree-class coupling keeps every non-gesture
        # subject byte-identical (the realised constraint only ever
        # rescues a gesture that would otherwise be dropped, never
        # churns a clean enumerated line).
        pitch_levels=(
            list(cand.pitch_levels) if cand.gesture is not None else []
        ),
    )
    # Phase 4a: Answer generation.
    if brief.answer_interval == 8:
        answer_type: str = "octave"
    else:
        answer_type = _detect_answer_type(
            degrees=subject_degrees,
            opening_degree=brief.opening_degree,
        )
    answer_degrees, answer_durations = generate_answer(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_type=answer_type,
        opening_degree=brief.opening_degree,
        subject_modulates=brief.subject_modulates,
        answer_key_path=brief.answer_key_path,
        home_key=brief.home_key,
    )
    # #0056: the countersubject accompanies the ANSWER at the second
    # exposition entry, not only the subject. A CS solved against the
    # subject alone is single counterpoint; the tonally-mutated answer
    # then clangs against it on entry strong beats. Solve the CS as
    # DOUBLE counterpoint by handing it the answer as a SECOND fixed
    # voice (the solver's consonance gate and parallel guard iterate
    # all fixed voices; a soft coupling relaxes rather than emptying the
    # feasible set, unlike a hard answer-gate which exhausted the retry
    # budget). The answer shares the subject's rhythm so it aligns the
    # same way; its realised contour comes from the shared authority.
    answer_onsets: list[Fraction] = build_onset_list(durations=answer_durations)
    answer_pls: list[int] = (
        answer_pitch_levels(
            subject_degrees=subject_degrees,
            answer_degrees=answer_degrees,
            subject_pitch_levels=cand.pitch_levels,
        )
        if cand.gesture is not None else []
    )
    fixed_answer: FixedVoice = FixedVoice(
        degrees=answer_degrees,
        durations=answer_durations,
        onsets=answer_onsets,
        distance=brief.inversion_distances[0],
        # Mirror fixed_subject's #0028 gating: the realised-pitch
        # coupling (and the SELECTION-time realised-clean filter) is on
        # only for gesture-born subjects, so `coupled` stays True iff
        # the subject is coupled -- the enumerated path is unchanged
        # except for the new degree-class answer constraints.
        pitch_levels=answer_pls,
    )
    # #0056 dud filter: screen the (subject, answer) set for a strong
    # beat where NO CS degree is consonant with both (a forced clang no
    # CS can dodge). Cheap degree-class arithmetic -- runs before the
    # expensive CS solve, so a genuinely infeasible pair is dropped
    # without paying for a CP-SAT solve. Rare now that the Step 2 R014
    # relaxation no longer manufactures false duds; the DEBUG log keeps
    # it as an instrument (KEEP/DUD per candidate, with the offending
    # beat) when generation is traced.
    dud_beats: list[tuple[Fraction, list[int]]] = double_counterpoint_dud_beats(
        fixed_voices=[fixed_subject, fixed_answer],
        inversion_distances=brief.inversion_distances,
        mode=brief.mode,
        metre=brief.metre,
        span=sum(subject_durations),
    )
    gesture_tag: str = cand.gesture if cand.gesture is not None else "enum"
    if dud_beats:
        onset0, degs0 = dud_beats[0]
        _logger.debug(
            "DUD seed=%d head=%s gesture=%s: %d forced-clang beat(s); "
            "first @%s subj=%d ans=%d (no consonant CS)",
            seed, tuple(cand.km_degrees), gesture_tag, len(dud_beats),
            onset0, degs0[0], degs0[1],
        )
        return None
    _logger.debug(
        "KEEP seed=%d head=%s gesture=%s subj=%s ans=%s: "
        "double-counterpoint feasible",
        seed, tuple(cand.km_degrees), gesture_tag,
        tuple(subject_degrees), tuple(answer_degrees),
    )
    # Phase 4b: CS1 generation as double counterpoint against subject + answer.
    cs1_gen: tuple[list[int], list[int], list[Fraction], str] | None = generate_countersubject(
        brief=brief,
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        km_degrees=cand.km_degrees,
        km_durations=cand.km_durations,
        fixed_voices=[fixed_subject, fixed_answer],
        harmonic_slots=harmonic_slots,
        objective_weights=objective_weights,
        max_leap_diatonic=max_leap_diatonic,
        rng=rng,
        zones=zones,
        stretto_offset=cand.km_stretto_offset,
    )
    if cs1_gen is None:
        _logger.debug("  CS1 infeasible for subject %s, skipping", cand.km_degrees)
        return None
    cs1_degrees, cs1_pitch_levels, cs1_durations, cs1_transform = cs1_gen
    # Build cell catalogue with subject + CS1
    zone_bounds: dict[str, tuple[int, int]] = {
        "kopfmotiv": (0, zones.kopfmotiv_end),
        "fortspinnung": (zones.kopfmotiv_end, zones.fortspinnung_end),
        "kadenz": (zones.fortspinnung_end, zones.kadenz_end),
    }
    catalogue: CellCatalogue = build_cell_catalogue(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs1_degrees,
        cs_durations=cs1_durations,
        answer_degrees=None,
        answer_durations=None,
        zone_boundaries=zone_bounds,
    )
    # Pair quality gate
    pair_score: PairQualityScore = score_pair_quality(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs1_degrees,
        cs_durations=cs1_durations,
        brief=brief,
        harmonic_slots=harmonic_slots,
        cell_catalogue=catalogue,
    )
    _logger.debug(
        "  Pair quality: total=%.3f hard_violations=%d fragment_yield=%d seq=%d",
        pair_score.total, pair_score.hard_violations,
        pair_score.fragment_yield, pair_score.sequenceable_levels,
    )
    if pair_score.hard_violations > 0:
        _logger.debug(
            "  REJECTED: hard_violations=%d for subject %s",
            pair_score.hard_violations, cand.km_degrees,
        )
        return None
    if brief.genre == "invention" and pair_score.sequenceable_levels == 0:
        _logger.debug(
            "  REJECTED: seq=0 unusable for invention, subject %s",
            cand.km_degrees,
        )
        return None
    # Phase 5: CS2 (if needed)
    cs2_degrees: list[int] | None = None
    cs2_pitch_levels: list[int] | None = None
    cs2_durations: list[Fraction] | None = None
    cs2_transform: str | None = None
    if brief.voice_count >= 3 and len(brief.inversion_distances) >= 2:
        cs1_onsets: list[Fraction] = build_onset_list(durations=cs1_durations)
        fixed_cs1: FixedVoice = FixedVoice(
            degrees=cs1_degrees,
            durations=cs1_durations,
            onsets=cs1_onsets,
            distance=brief.inversion_distances[1],
            pitch_levels=(
                list(cs1_pitch_levels) if cand.gesture is not None else []
            ),
        )
        cs2_gen: tuple[list[int], list[int], list[Fraction], str] | None = generate_countersubject(
            brief=brief,
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            km_degrees=cand.km_degrees,
            km_durations=cand.km_durations,
            fixed_voices=[fixed_subject, fixed_cs1],
            harmonic_slots=harmonic_slots,
            objective_weights=objective_weights,
            max_leap_diatonic=max_leap_diatonic,
            rng=rng,
            zones=zones,
            stretto_offset=cand.km_stretto_offset,
        )
        if cs2_gen is not None:
            cs2_degrees, cs2_pitch_levels, cs2_durations, cs2_transform = cs2_gen
            catalogue = build_cell_catalogue(
                subject_degrees=subject_degrees,
                subject_durations=subject_durations,
                cs_degrees=cs1_degrees,
                cs_durations=cs1_durations,
                answer_degrees=cs2_degrees,
                answer_durations=cs2_durations,
                zone_boundaries=zone_bounds,
            )
        # #0076: a voice_count >= 3 genre needs cs2 for its third voice
        # (the three_part_exposition recipe states counter_subject_2). A
        # candidate whose cs2 solve failed cannot satisfy it, so REJECT it
        # and keep searching — mirroring the cs1-infeasible skip above —
        # rather than returning a pair the recipe will abort on downstream
        # (D010 prevent at source, not a downstream patch). Two-voice genres
        # never enter the cs2 block, so this is inert for them.
        if cs2_degrees is None:
            _logger.debug(
                "  cs2 infeasible for voice_count=%d subject %s, skipping",
                brief.voice_count, cand.km_degrees,
            )
            return None
    generate_codetta(
        brief=brief,
        kadenz_last_degree=subject_degrees[-1],
        answer_opening_degree=answer_degrees[0],
        rng=rng,
    )
    # Final catalogue rebuild with answer
    catalogue = build_cell_catalogue(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs1_degrees,
        cs_durations=cs1_durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        zone_boundaries=zone_bounds,
        bar_length=bl,
        metre=brief.metre,
    )
    # Build cell tables (vertical + horizontal)
    tables: CellTables = build_cell_tables(
        cells=list(catalogue.cells),
        inversion_distances=brief.inversion_distances,
        metre=brief.metre,
        bar_length=bl,
    )
    # Rejection: at least 2 episode-fit cells
    if len(tables.episode_fit_cells) < 2:
        _logger.warning(
            "  REJECTED: episode_fit_cells=%d < 2 for subject %s",
            len(tables.episode_fit_cells),
            subject_degrees,
        )
        return None
    # Inventions: at least one pair clean at transposition +/-1
    if brief.genre == "invention":
        has_step_seq: bool = any(
            entry.transposition in (-1, 1)
            for elist in tables.vertical.values()
            for entry in elist
        )
        if not has_step_seq:
            _logger.warning(
                "  REJECTED: no step-sequence cell pair for invention, subject %s",
                subject_degrees,
            )
            return None
    _logger.info("Seed %d: subject passed all gates", seed)
    if cand.gesture is not None:
        _logger.info("  kopfmotiv seeded by head gesture %r", cand.gesture)
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        answer_type=answer_type,
        cs1_degrees=cs1_degrees,
        cs1_durations=cs1_durations,
        cs2_degrees=cs2_degrees,
        cs2_durations=cs2_durations,
        subject_pitch_levels=cand.pitch_levels,
        cs1_pitch_levels=cs1_pitch_levels,
        cs2_pitch_levels=cs2_pitch_levels,
        zones=zones,
        home_key=brief.home_key,
        metre=brief.metre,
        stretto_offset=cand.km_stretto_offset,
        cs1_transform=cs1_transform,
        cs2_transform=cs2_transform,
        cell_catalogue=catalogue,
        cell_tables=tables,
        gesture=cand.gesture,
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


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _detect_answer_type(
    degrees: list[int],
    opening_degree: int,
) -> str:
    """Determine whether the subject requires a tonal or real answer."""
    if opening_degree == 1:
        boundary_region: frozenset[int] = frozenset({5, 6, 7})
    else:
        boundary_region = frozenset({1, 2, 3, 4})
    for deg in degrees:
        if deg in boundary_region:
            return "tonal"
    return "real"


# ---------------------------------------------------------------------------
# Piece-clean pair gate (v1_3_plan item 11, ruling B: the D013/R015
# common-offset statement walk lives IN the generator -- relocated
# verbatim from driver._generate_piece_clean_pair, same derived-seed
# stride and span cap, so the pipeline output is byte-identical
# including the burned-seed sequence. PR-011/012 attack sampling
# stays as the cheap internal filter; this walk is the authority.
# ---------------------------------------------------------------------------

MAX_PAIR_ATTEMPTS: int = 30
_PAIR_SEED_STRIDE: int = 100_003  # prime stride keeps retry seeds disjoint

# #0027 Move 4: the line-span constraint is now a RELAXABLE cost in the
# continuation / CS solve (LINE_SPAN_SOFT_TARGET, priced by
# LINE_SPAN_EXCESS_PENALTY), so the solve prefers a coupled line and only
# a sanctioned gesture that cannot be kept narrow widens the hand. The
# former hard reject at 13 is demoted to a high SAFETY CEILING that fires
# only on a genuinely unplayable span (a wider subject occupies most of a
# hand by itself: no octave anchoring can then keep the two voices both
# coupled, spacing <= 30, and uncrossed, L004). v1 texture calibration.
MAX_LINE_SPAN_DIATONIC: int = LINE_SPAN_SAFETY_CEILING


# The octave-invariant hard faults the statement walk always rejects on:
# parallels survive any octave anchoring, an unprepared dissonance is a
# clang at any transposition. A crossed minor 2nd is NOT here — check_piece
# does not emit it (the clash is stepwise, so #0062's leap-isolation test
# never fires), and a crossing's quality (major vs minor 2nd) is mode-
# dependent, so unlike these it is NOT judged across every journey mode but
# in the home key alone (see _attempt_pair, #0067).
_PAIR_GATE_HARD_KINDS: tuple[str, ...] = (
    "parallel_perfect", "unprepared_dissonance",
)


def _realise_statement_notes(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    key: str,
    metre: tuple[int, int],
) -> list:
    """Realise the canonical (upper = subject oct 5, lower = cs oct 4)
    statement in *key*. The ONE realiser the gate and CS selection both use,
    so they cannot drift on the anchor — load-bearing because crossing is
    octave-sensitive (parallels are not)."""
    from subject_generator.harmony import realise_statement_voices
    return realise_statement_voices(
        voices=[
            (list(subject_degrees), list(subject_durations), list(subject_pitch_levels), 5),
            (list(cs_degrees), list(cs_durations), list(cs_pitch_levels), 4),
        ],
        key=key,
        metre=metre,
    )


def _realise_pair_statement(pair: GeneratedSubjectPair, key: str) -> list:
    """The pair's canonical statement alignment in *key* (subject above CS)."""
    return _realise_statement_notes(
        subject_degrees=pair.subject_degrees,
        subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels,
        cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations,
        cs_pitch_levels=pair.cs1_pitch_levels,
        key=key,
        metre=pair.metre,
    )


def _crossed_minor_seconds(notes: list) -> list:
    """Vertical minor 2nds (a semitone) where the lower-role voice (1, the
    countersubject) crosses ABOVE the upper-role voice (0, the subject) —
    the harsh 'wrong-side' semitone the ear flags (#0067, seed 44 bar 2.5).

    The discriminator the ear uses, confirmed across the M0 batch: an
    UNCROSSED minor 2nd (subject above CS) and a CROSSED MAJOR 2nd (seeds
    13/3331, liked) are both tolerated; only the crossed semitone offends.
    check_piece misses it because the notes are stepwise (no leap isolation,
    so the #0062 detector is silent), which is why this lives in the gate.

    Sampled at every onset — the sounding sonority changes only at attacks —
    so a clash where one voice sustains under the other's attack is caught.
    Returns a PieceFault per offending offset so the gate and its rejection
    log treat it like any other intrinsic statement fault."""
    from checker.piece_checker import PieceFault
    hits: list = []
    for t in sorted({n.onset for n in notes}):
        sounding: dict = {}
        for n in notes:
            if n.onset <= t < n.onset + n.duration:
                sounding[n.voice] = n
        upper = sounding.get(0)
        lower = sounding.get(1)
        if upper is None or lower is None:
            continue
        if lower.pitch > upper.pitch and (lower.pitch - upper.pitch) % 12 == 1:
            hits.append(PieceFault(
                kind="crossed_minor_second",
                onset=t,
                voices=(0, 1),
                detail=(
                    f"crossed minor 2nd: countersubject (v1, {lower.pitch}) a "
                    f"semitone ABOVE the subject (v0, {upper.pitch}) — the harsh "
                    f"'wrong-side' clash the ear flags (#0067)"
                ),
            ))
    return hits


def _statement_hard_faults(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    key: str,
    metre: tuple[int, int],
) -> list:
    """Octave-invariant hard faults (parallels, unprepared dissonances) in the
    canonical statement in *key*. Raw-list core shared by the pair object
    wrapper and the multi-key authority."""
    from checker.piece_checker import check_piece
    notes = _realise_statement_notes(
        subject_degrees=subject_degrees, subject_durations=subject_durations,
        subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
        cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
        key=key, metre=metre,
    )
    return [f for f in check_piece(notes=notes, metre=metre)
            if f.kind in _PAIR_GATE_HARD_KINDS]


def _pair_statement_faults(
    pair: GeneratedSubjectPair,
    key: str,
) -> list:
    """Hard faults intrinsic to the pair in its canonical statement
    alignment in *key* (subject above CS). Parallels found here are
    octave-invariant. Thin pair wrapper over _statement_hard_faults."""
    return _statement_hard_faults(
        subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels, cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations, cs_pitch_levels=pair.cs1_pitch_levels,
        key=key, metre=pair.metre,
    )


def _pair_gate_keys(brief: ResolvedBrief) -> list[str]:
    """One representative key per mode the journey visits -- interval
    classes are transposition-invariant, so only the mode matters."""
    keys: list[str] = []
    modes_seen: set[str] = set()
    for key in [brief.home_key] + brief.subject_key_path:
        mode: str = "minor" if key.endswith("m") else "major"
        if mode not in modes_seen:
            modes_seen.add(mode)
            keys.append(key)
    return keys


def statement_pair_faults(
    subject_degrees: list[int],
    subject_durations: list,
    subject_pitch_levels: list[int],
    cs_degrees: list[int],
    cs_durations: list,
    cs_pitch_levels: list[int],
    brief: ResolvedBrief,
    metre: tuple[int, int],
) -> list:
    """THE single authority for the hard faults the pair gate flags on an
    (upper = subject, lower = cs1) statement: D013 parallels + unprepared
    dissonances in EVERY journey-mode key, plus a HOME-key crossed minor 2nd
    when REJECT_CROSSED_MINOR_SECOND (#0067).

    Both the pair gate (_attempt_pair) and CS selection
    (countersubject._cs_realised_clean) call this, so the gate predicate and
    the predicate the CS solver optimises toward cannot drift -- the drift
    (selection omitting the crossing and using a wider anchor) is what dropped
    gesture heads to enumerated fallback (#0028)."""
    faults: list = []
    for key in _pair_gate_keys(brief=brief):
        faults.extend(_statement_hard_faults(
            subject_degrees=subject_degrees, subject_durations=subject_durations,
            subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
            cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
            key=key, metre=metre,
        ))
    # The crossing is mode-dependent, so it is judged in the HOME key alone --
    # the key the audition plays and the ear ruled on (#0067).
    if REJECT_CROSSED_MINOR_SECOND:
        faults.extend(_crossed_minor_seconds(notes=_realise_statement_notes(
            subject_degrees=subject_degrees, subject_durations=subject_durations,
            subject_pitch_levels=subject_pitch_levels, cs_degrees=cs_degrees,
            cs_durations=cs_durations, cs_pitch_levels=cs_pitch_levels,
            key=brief.home_key, metre=metre,
        )))
    return faults


# Retry attempts run SERIALLY (W=1). The countersubject solves -- the bulk of
# an attempt's cost -- are now fanned out across a shared, bounded thread pool
# (see countersubject.py `_solve_best_cs_safe`), so one attempt already uses
# every core. Running attempts concurrently on top of that does NOT help: the
# per-attempt SUBJECT solve it would overlap is small, while each speculative
# attempt drags its whole GIL-bound CS SELECTION (a `check_piece` per kept
# candidate) into contention with the others -- measured catastrophic (a
# >15x regression at W=8). Serial attempts keep each attempt on the full pool
# and add no speculative GIL pressure. Byte-identical either way (generate()
# returns the lowest-index passer).
PAIR_ATTEMPT_WORKERS: int = 1


def _attempt_pair(
    brief: ResolvedBrief,
    attempt: int,
    clamp_span: bool = False,
) -> GeneratedSubjectPair | None:
    """Run one raw-generation attempt; return its pair iff it clears the
    line-span cap and the D013/R015 statement walk in every journey mode,
    else None. Attempts are independent (own derived seed, no shared
    mutable state), so they are safe to run concurrently.

    `clamp_span` (#0098): forwarded to the raw generation and the safety
    ceiling. Default False is the natural pass; True (the re-span pass) tightens
    the span budget to the scored consort compass."""
    import dataclasses as _dc
    seed: int = brief.seed + attempt * _PAIR_SEED_STRIDE
    attempt_brief: ResolvedBrief = _dc.replace(brief, seed=seed)
    _logger.info(
        "generating subject pair (seed %d, attempt %d)...", seed, attempt + 1,
    )
    pair: GeneratedSubjectPair = _generate_raw(
        brief=attempt_brief, clamp_span=clamp_span,
    )
    subject_span: int = max(pair.subject_pitch_levels) - min(pair.subject_pitch_levels)
    cs_span: int = max(pair.cs1_pitch_levels) - min(pair.cs1_pitch_levels)
    # #0098: on the natural pass the safety ceiling is MAX_LINE_SPAN_DIATONIC
    # (byte-identical); on the re-span pass it tightens to the scored consort
    # compass, the last line of R014 defence — a pair wider than the tightest
    # voice's compass is genuinely unplayable (no octave seats it), rejected at
    # generation, not written off the instrument.
    span_ceiling: int = _clamp_to_budget(
        constant=MAX_LINE_SPAN_DIATONIC, brief=brief, clamp_span=clamp_span,
    )
    if max(subject_span, cs_span) > span_ceiling:
        _logger.info(
            "pair from seed %d rejected: line span %d diatonic steps "
            "exceeds the safety ceiling %d (the line-span SOFT cost in the "
            "solve preferred narrower; this pair is genuinely unplayable)",
            seed, max(subject_span, cs_span), span_ceiling,
        )
        return None
    # The pair gate predicate -- the single authority CS selection also calls
    # (statement_pair_faults), so the two cannot drift (#0028). Parallels and
    # unprepared dissonances in every journey-mode key; a crossed minor 2nd in
    # the home key when REJECT_CROSSED_MINOR_SECOND (#0067).
    faults: list = statement_pair_faults(
        subject_degrees=pair.subject_degrees,
        subject_durations=pair.subject_durations,
        subject_pitch_levels=pair.subject_pitch_levels,
        cs_degrees=pair.cs1_degrees,
        cs_durations=pair.cs1_durations,
        cs_pitch_levels=pair.cs1_pitch_levels,
        brief=brief,
        metre=pair.metre,
    )
    if faults:
        _log_statement_rejection(pair=pair, seed=seed, faults=faults)
        return None
    return pair


def _log_statement_rejection(
    pair: GeneratedSubjectPair,
    seed: int,
    faults: list,
) -> None:
    """Surface a statement-walk rejection. A plain enumerated pair is an
    expected retry step (INFO). A GESTURE-born pair is not: a gesture led
    the pool yet its pair hit D013 in the statement walk, so generate()
    will fall back to a plain subject and the gesture's character is lost
    -- that substitution must be VISIBLE (#0028, L021-style), not silent. The fix is the gesture-vs-CS
    coupling at source (#0028 ask 1), not this signal."""
    kinds: list[str] = [f.kind for f in faults]
    if pair.gesture is None:
        _logger.info(
            "pair from seed %d rejected: %d intrinsic statement fault(s): %s",
            seed, len(faults), kinds,
        )
        return
    _logger.warning(
        "gesture %r led the pool for seed %d but its pair was rejected by "
        "the D013/R015 statement walk (%d fault(s): %s); generate() falls "
        "back to an enumerated subject and the gesture's character is lost. "
        "Fix the gesture-vs-CS coupling at source (#0028).",
        pair.gesture, seed, len(faults), kinds,
    )


def _warm_lazy_caches() -> None:
    """Build the module-level lazy caches once, before any concurrency, so
    the parallel attempts only ever read them (the inits are benignly racy
    but warming keeps the first batch from rebuilding them redundantly)."""
    from subject_generator.countersubject import _load_cs_weights
    from subject_generator.gestures import load_head_gestures
    from subject_generator.rhythm_enum import _load_km_templates
    _load_km_templates()
    _load_cs_weights()
    load_head_gestures()


def _run_attempts(
    brief: ResolvedBrief,
    attempts: int,
    clamp_span: bool,
) -> GeneratedSubjectPair | None:
    """The deterministic derived-seed retry loop: return the LOWEST-index pair
    that clears the line-span cap and the D013/R015 statement walk, or None
    when none of `attempts` does. Runs on the bounded thread pool, in batches;
    byte-identical to a sequential first-pass-wins loop (the lowest-index
    passer wins). `clamp_span` selects the natural (#0098 master-identical) or
    the fallback re-span generation."""
    with ThreadPoolExecutor(max_workers=PAIR_ATTEMPT_WORKERS) as pool:
        for base in range(0, attempts, PAIR_ATTEMPT_WORKERS):
            batch: list[int] = list(
                range(base, min(base + PAIR_ATTEMPT_WORKERS, attempts))
            )
            for pair in pool.map(
                lambda a: _attempt_pair(
                    brief=brief, attempt=a, clamp_span=clamp_span,
                ),
                batch,
            ):
                if pair is not None:
                    return pair
    return None


def generate(
    brief: ResolvedBrief,
    max_attempts: int | None = None,
) -> GeneratedSubjectPair:
    """Generate a PIECE-CLEAN subject pair: raw generation along a
    deterministic derived-seed sequence until one passes the full
    D013/R015 statement walk in every journey mode plus the line-span
    cap (D010: the generator prevents; the piece checker still
    detects). Same brief + seed -> same pair, always.

    The deterministic retry attempts run on a thread pool, in batches, and
    the LOWEST-index passing pair is returned -- byte-identical to the old
    sequential first-pass-wins loop. CP-SAT releases the GIL during solve,
    so the attempts overlap; the win is capped at about one attempt's
    latency, which a small pool reaches.

    `max_attempts` defaults to the production `MAX_PAIR_ATTEMPTS` (the D015
    substitution budget, load-bearing for hard seeds -- see #0030). A
    DIAGNOSTIC caller (gesture_sweep, #0029) may pass a lower cap to
    fast-fail dead seeds; because the lowest-index passing pair always
    wins, any cap that is at least as large as a feasible seed's first
    success yields the identical pair -- only seeds whose first success
    lies beyond the cap are reported infeasible. Never lower the
    production default; that would turn slow-success into fast-failure
    batch-wide.

    #0098 (least intervention): the FIRST pass is unclamped — byte-identical to
    the keyboard for any forces. For scored consort forces, if that natural
    pair's subject does not octave-seat in every recorder voice
    (`_pair_seats_in_forces`), and only then, a SECOND pass re-spans with the
    span budget bound to the tightest voice's compass (R014, A006), yielding a
    narrower seatable subject. A consort subject that already fits the recorder
    (seed 42) never reaches the second pass, so it is generated exactly as
    master does — no soft target reshapes it into the voices' parallels."""
    attempts: int = MAX_PAIR_ATTEMPTS if max_attempts is None else max_attempts
    assert attempts >= 1, (
        f"max_attempts must be >= 1, got {attempts}; the retry budget "
        f"needs at least one attempt"
    )
    _warm_lazy_caches()
    # Natural pass: master-identical generation (no compass clamp).
    natural: GeneratedSubjectPair | None = _run_attempts(
        brief=brief, attempts=attempts, clamp_span=False,
    )
    if natural is not None and _pair_seats_in_forces(pair=natural, brief=brief):
        return natural
    # The natural subject does not seat in the scored consort compass (or no
    # natural pair survived): re-span bound to the tightest voice (#0098). The
    # keyboard never reaches here (`_pair_seats_in_forces` is always True when
    # forces is None), so the keyboard corpus is byte-identical.
    if brief.forces is not None:
        respanned: GeneratedSubjectPair | None = _run_attempts(
            brief=brief, attempts=attempts, clamp_span=True,
        )
        if respanned is not None:
            return respanned
    assert natural is not None, (
        f"No piece-clean pair within {attempts} attempts from seed "
        f"{brief.seed} (neither the natural nor the re-span pass produced one)."
    )
    return natural
