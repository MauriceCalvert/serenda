"""CP-SAT subject generation pipeline."""

import logging
import random
from fractions import Fraction

from src.answer_generator import generate_answer
from src.domain import GeneratedSubjectPair, ResolvedBrief, SubjectZones
from src.subject_generator.sg_codetta import generate_codetta
from src.subject_generator.sg_cells import (
    CellCatalogue,
    build_cell_catalogue,
)
from src.subject_generator.sg_constants import (
    ASCENDING_BONUS,
    CONTRARY_MOTION_BONUS,
    CS_RHYTHM_CANDIDATES_MAX,
    FIGURE_WEIGHT,
    HARMONIC_DIRECTION_BONUS,
    OBLIQUE_MOTION_BONUS,
    OSCILLATION_PENALTY,
    SOLVER_TIME_LIMIT_MS,
    SUSPENSION_CHAIN_BONUS,
    SUSPENSION_INDIVIDUAL_BONUS,
    TONIC_MAX_RECURRENCE,
    TRANSFORM_SAFETY_ORDER,
)
from src.subject_generator.sg_objective import (
    PairQualityScore,
    score_pair_quality,
)
from src.subject_generator.sg_transform import (
    TransformResult,
    generate_cs_kopfmotiv_candidates,
)
from src.subject_generator.sg_kopfmotiv import search_kopfmotiv
from src.subject_generator.sg_layer1_harmony import build_harmonic_skeleton
from src.subject_generator.sg_metre import bar_length, build_onset_list
from src.subject_generator.sg_rhythm_enum import (
    classify_beats,
    enumerate_rhythm_patterns,
    score_rhythmic_complementarity,
)
from src.subject_generator.sg_solver import (
    FixedVoice,
    ObjectiveWeights,
    SolverContext,
    solve_pitch_sequence,
)
from src.subject_generator.sg_zones import (
    compute_zone_boundaries,
    zone_durations,
)


_logger: logging.Logger = logging.getLogger(__name__)

KADENZ_CLOSING_DEGREES_MAJOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MINOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MODULATING: frozenset[int] = frozenset({1})

DEFAULT_TOP_N: int = 1


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate(
    brief: ResolvedBrief,
) -> GeneratedSubjectPair:
    """Orchestrate the full CP-SAT subject generation pipeline."""
    results: list[GeneratedSubjectPair] = generate_n(
        brief=brief,
        top_n=DEFAULT_TOP_N,
    )
    return results[0]


def generate_n(
    brief: ResolvedBrief,
    top_n: int = DEFAULT_TOP_N,
) -> list[GeneratedSubjectPair]:
    """Return the top_n distinct subjects ranked by score."""
    rng: random.Random = random.Random(brief.seed)
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = rng.randint(
        brief.subject_length_bars[0],
        brief.subject_length_bars[1],
    )
    _logger.info("length_bars=%d, bar_length=%s", length_bars, bl)

    # Phase 0: Harmonic skeleton.
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief,
        length_bars=length_bars,
        rng=rng,
    )
    _logger.info("harmonic_slots=%s", harmonic_slots)

    # Phase 1: Rhythm enumeration per zone.
    zd: dict[str, Fraction] = zone_durations(
        brief=brief,
        length_bars=length_bars,
    )
    zone_rhythms: dict[str, list[list[Fraction]]] = {}
    for zone_name, dur in zd.items():
        if dur <= Fraction(0):
            zone_rhythms[zone_name] = []
            continue
        zone_onset: Fraction = Fraction(0)
        if zone_name == "fortspinnung":
            zone_onset = zd["kopfmotiv"]
        elif zone_name == "kadenz":
            zone_onset = zd["kopfmotiv"] + zd["fortspinnung"]
        zone_rhythms[zone_name] = enumerate_rhythm_patterns(
            zone_duration=dur,
            metre=brief.metre,
            zone_onset=zone_onset,
            zone=zone_name,
            notes_per_bar=brief.notes_per_bar,
            bl=bl,
        )
    for zn, pats in zone_rhythms.items():
        _logger.info("zone %s: %d patterns", zn, len(pats))
        for p in pats:
            _logger.info("  %s", [float(d) for d in p])

    # Phase 2: Kopfmotiv search.
    km_patterns: list[list[Fraction]] = zone_rhythms.get("kopfmotiv", [])
    assert len(km_patterns) > 0, (
        "No Kopfmotiv rhythm patterns. Check notes_per_bar and kopfmotiv_length."
    )
    kopfmotiv_candidates = search_kopfmotiv(
        brief=brief,
        harmonic_slots=harmonic_slots,
        rhythm_patterns=km_patterns,
        rng=rng,
    )
    assert len(kopfmotiv_candidates) > 0, (
        "No valid Kopfmotiv candidates found. "
        "Try a different archetype, opening_degree, or affect."
    )
    _logger.info("kopfmotiv candidates: %d", len(kopfmotiv_candidates))
    for i, km in enumerate(kopfmotiv_candidates):
        _logger.info("  [%d] deg=%s dur=%s score=%.4f ndist=%d",
                      i, km.degrees, [float(d) for d in km.durations],
                      km.score, km.n_distinct_durations)

    # Phase 3: Continuation search — collect ALL feasible subjects.
    objective_weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=FIGURE_WEIGHT,
        oscillation_penalty=OSCILLATION_PENALTY,
        ascending_bonus=ASCENDING_BONUS,
        contrary_motion_bonus=CONTRARY_MOTION_BONUS,
        oblique_motion_bonus=OBLIQUE_MOTION_BONUS,
    )
    closing_degrees: frozenset[int] = (
        KADENZ_CLOSING_DEGREES_MODULATING if brief.subject_modulates
        else KADENZ_CLOSING_DEGREES_MAJOR if brief.mode == "major"
        else KADENZ_CLOSING_DEGREES_MINOR
    )
    max_leap_diatonic: int = _semitones_to_diatonic_leap(
        max_leap_semitones=brief.interval_vocabulary.max_leap_semitones,
    )

    # Each candidate: (km, fort_degrees, kad_degrees, fort_rhythm, kad_rhythm, score)
    all_subjects: list[tuple] = []
    seen_degree_seqs: set[tuple[int, ...]] = set()
    n_fort_infeasible: int = 0
    n_kad_infeasible: int = 0

    for km in kopfmotiv_candidates:
        km_intervals: tuple[int, ...] = _extract_km_intervals(degrees=km.degrees)
        for fort_rhythm in zone_rhythms.get("fortspinnung", [[]]):
            if not fort_rhythm:
                continue
            fort_onset: Fraction = zd["kopfmotiv"]
            fort_strong, fort_weak = classify_beats(
                durations=fort_rhythm,
                zone_onset=fort_onset,
                metre=brief.metre,
            )
            fort_ctx: SolverContext = SolverContext(
                mode=brief.mode,
                metre=brief.metre,
                harmonic_slots=harmonic_slots,
                inversion_distances=brief.inversion_distances,
                durations=fort_rhythm,
                zone_onset=fort_onset,
                strong_indices=fort_strong,
                weak_indices=fort_weak,
                fixed_voices=[],
                kopfmotiv_intervals=km_intervals,
                zone_tag="fortspinnung",
                closing_degrees=None,
                tonic_max_recurrence=TONIC_MAX_RECURRENCE,
                max_leap_diatonic=max_leap_diatonic,
                contour=brief.contour,
                ascending_bias=brief.interval_vocabulary.ascending_bias,
                objective_weights=objective_weights,
                time_limit_ms=SOLVER_TIME_LIMIT_MS,
            )
            fort_result: list[int] | None = solve_pitch_sequence(ctx=fort_ctx)
            if fort_result is None:
                n_fort_infeasible += 1
                continue
            for kad_rhythm in zone_rhythms.get("kadenz", [[]]):
                if not kad_rhythm:
                    continue
                kad_onset: Fraction = fort_onset + sum(fort_rhythm)
                kad_strong, kad_weak = classify_beats(
                    durations=kad_rhythm,
                    zone_onset=kad_onset,
                    metre=brief.metre,
                )
                kad_ctx: SolverContext = SolverContext(
                    mode=brief.mode,
                    metre=brief.metre,
                    harmonic_slots=harmonic_slots,
                    inversion_distances=brief.inversion_distances,
                    durations=kad_rhythm,
                    zone_onset=kad_onset,
                    strong_indices=kad_strong,
                    weak_indices=kad_weak,
                    fixed_voices=[],
                    kopfmotiv_intervals=None,
                    zone_tag="kadenz",
                    closing_degrees=closing_degrees,
                    tonic_max_recurrence=99,
                    max_leap_diatonic=max_leap_diatonic,
                    contour="descending",
                    ascending_bias=0.3,
                    objective_weights=objective_weights,
                    time_limit_ms=SOLVER_TIME_LIMIT_MS,
                )
                kad_result: list[int] | None = solve_pitch_sequence(ctx=kad_ctx)
                if kad_result is None:
                    n_kad_infeasible += 1
                    continue
                deg_seq: tuple[int, ...] = (
                    tuple(km.degrees) + tuple(fort_result) + tuple(kad_result)
                )
                if deg_seq in seen_degree_seqs:
                    continue
                seen_degree_seqs.add(deg_seq)
                all_subjects.append((
                    km, fort_result, kad_result,
                    fort_rhythm, kad_rhythm, km.score,
                ))

    _logger.info(
        "Phase 3 complete: %d unique subjects, %d fort infeasible, %d kad infeasible",
        len(all_subjects), n_fort_infeasible, n_kad_infeasible,
    )

    assert len(all_subjects) > 0, (
        "No valid subject found after exhaustive search. "
        "All (Kopfmotiv, rhythm) combinations were INFEASIBLE. "
        "Try a different archetype, affect, or relax stretto requirements."
    )

    # Sort by score descending; take top_n.
    all_subjects.sort(key=lambda x: x[5], reverse=True)
    selected: list[tuple] = all_subjects[:top_n]

    for i, (km, fd, kd, fr, kr, sc) in enumerate(selected):
        _logger.info(
            "  subject[%d]: km=%s fort=%s kad=%s dur=%s score=%.4f",
            i, km.degrees, fd, kd,
            [float(d) for d in list(km.durations) + list(fr) + list(kr)],
            sc,
        )

    # Phase 4+: CS, answer, codetta for each selected subject.
    results: list[GeneratedSubjectPair] = []
    zones: SubjectZones = compute_zone_boundaries(
        brief=brief,
        length_bars=length_bars,
    )

    for km, fort_degrees, kad_degrees, fort_rhythm, kad_rhythm, _ in selected:
        km_rhythm: list[Fraction] = list(km.durations)
        subject_degrees: list[int] = list(km.degrees) + fort_degrees + kad_degrees
        subject_durations: list[Fraction] = (
            list(km_rhythm) + list(fort_rhythm) + list(kad_rhythm)
        )
        subject_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
        fixed_subject: FixedVoice = FixedVoice(
            degrees=subject_degrees,
            durations=subject_durations,
            onsets=subject_onsets,
            distance=brief.inversion_distances[0],
        )
        # Phase 4: CS1 generation (transformation-guided with CP-SAT fallback)
        cs1_gen: tuple[list[int], list[Fraction], str] | None = _generate_countersubject(
            brief=brief,
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            km_degrees=km.degrees,
            km_durations=tuple(km.durations),
            fixed_voices=[fixed_subject],
            harmonic_slots=harmonic_slots,
            objective_weights=objective_weights,
            max_leap_diatonic=max_leap_diatonic,
            rng=rng,
            zones=zones,
        )
        if cs1_gen is None:
            _logger.info("  CS1 infeasible for subject %s, skipping", km.degrees)
            continue
        cs1_degrees, cs1_durations, cs1_transform = cs1_gen
        # Build cell catalogue with subject + CS1
        catalogue: CellCatalogue = build_cell_catalogue(
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            cs_degrees=cs1_degrees,
            cs_durations=cs1_durations,
            answer_degrees=None,
            answer_durations=None,
            zone_boundaries={},
        )
        # Pair quality gate (log but do not assert hard_violations==0 yet;
        # the fallback path may produce acceptable results)
        pair_score: PairQualityScore = score_pair_quality(
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            cs_degrees=cs1_degrees,
            cs_durations=cs1_durations,
            brief=brief,
            harmonic_slots=harmonic_slots,
            cell_catalogue=catalogue,
        )
        _logger.info(
            "  Pair quality: total=%.3f hard_violations=%d fragment_yield=%d seq=%d",
            pair_score.total, pair_score.hard_violations,
            pair_score.fragment_yield, pair_score.sequenceable_levels,
        )
        # Phase 5: CS2 (if needed)
        cs2_degrees: list[int] | None = None
        cs2_durations: list[Fraction] | None = None
        cs2_transform: str | None = None
        if brief.voice_count >= 3 and len(brief.inversion_distances) >= 2:
            cs1_onsets: list[Fraction] = build_onset_list(durations=cs1_durations)
            fixed_cs1: FixedVoice = FixedVoice(
                degrees=cs1_degrees,
                durations=cs1_durations,
                onsets=cs1_onsets,
                distance=brief.inversion_distances[1],
            )
            cs2_gen: tuple[list[int], list[Fraction], str] | None = _generate_countersubject(
                brief=brief,
                subject_degrees=subject_degrees,
                subject_durations=subject_durations,
                km_degrees=km.degrees,
                km_durations=tuple(km.durations),
                fixed_voices=[fixed_subject, fixed_cs1],
                harmonic_slots=harmonic_slots,
                objective_weights=objective_weights,
                max_leap_diatonic=max_leap_diatonic,
                rng=rng,
                zones=zones,
            )
            if cs2_gen is not None:
                cs2_degrees, cs2_durations, cs2_transform = cs2_gen
                # Rebuild catalogue with CS2
                catalogue = build_cell_catalogue(
                    subject_degrees=subject_degrees,
                    subject_durations=subject_durations,
                    cs_degrees=cs1_degrees,
                    cs_durations=cs1_durations,
                    answer_degrees=cs2_degrees,
                    answer_durations=cs2_durations,
                    zone_boundaries={},
                )
        answer_type: str = _detect_answer_type(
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
            zone_boundaries={},
        )
        results.append(GeneratedSubjectPair(
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            answer_degrees=answer_degrees,
            answer_durations=answer_durations,
            answer_type=answer_type,
            cs1_degrees=cs1_degrees,
            cs1_durations=cs1_durations,
            cs2_degrees=cs2_degrees,
            cs2_durations=cs2_durations,
            zones=zones,
            home_key=brief.home_key,
            metre=brief.metre,
            cs1_transform=cs1_transform,
            cs2_transform=cs2_transform,
            cell_catalogue=catalogue,
        ))

    assert len(results) > 0, (
        "No subjects survived CS generation. "
        "All feasible subjects had infeasible CS."
    )
    _logger.info("Returning %d subjects", len(results))
    return results


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _complementary_notes_per_bar(
    notes_per_bar: tuple[int, int],
) -> tuple[int, int]:
    """Return a shifted note-count range for rhythmic contrast in CS voices."""
    return (max(1, notes_per_bar[0] - 1), max(2, notes_per_bar[1] - 1))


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


def _generate_countersubject(
    brief: ResolvedBrief,
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    km_degrees: tuple[int, ...],
    km_durations: tuple[Fraction, ...],
    fixed_voices: list[FixedVoice],
    harmonic_slots: list[str],
    objective_weights: ObjectiveWeights,
    max_leap_diatonic: int,
    rng: random.Random,
    zones: SubjectZones,
) -> tuple[list[int], list[Fraction], str] | None:
    """Generate CS using transformation-guided approach with CP-SAT fallback.

    Returns (degrees, durations, transform_name) or None if infeasible.
    """
    # Step 1: CS kopfmotiv via transformation
    cs_km_candidates: list[TransformResult] = generate_cs_kopfmotiv_candidates(
        subject_kopfmotiv_degrees=km_degrees,
        subject_kopfmotiv_durations=km_durations,
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        brief=brief,
        harmonic_slots=harmonic_slots,
        zone_onset=Fraction(0),
        metre=brief.metre,
    )
    cs_transform: str = "cp_sat_fallback"
    cs_km_degrees: list[int] | None = None
    cs_km_durations: list[Fraction] | None = None
    if cs_km_candidates:
        best_km: TransformResult = cs_km_candidates[0]
        cs_km_degrees = list(best_km.degrees)
        cs_km_durations = list(best_km.durations)
        cs_transform = best_km.transform_name
        _logger.info("  CS kopfmotiv transform: %s", cs_transform)
    # Step 2: CS body (fortspinnung + kadenz) via CP-SAT
    cs_weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=objective_weights.figure_weight,
        oscillation_penalty=objective_weights.oscillation_penalty,
        ascending_bonus=objective_weights.ascending_bonus,
        contrary_motion_bonus=objective_weights.contrary_motion_bonus,
        oblique_motion_bonus=objective_weights.oblique_motion_bonus,
        suspension_chain_bonus=SUSPENSION_CHAIN_BONUS,
        suspension_individual_bonus=SUSPENSION_INDIVIDUAL_BONUS,
        harmonic_direction_bonus=HARMONIC_DIRECTION_BONUS,
    )
    # Determine suspension types based on Jv
    susp_types: frozenset[str] = frozenset()
    if any(d == 7 for d in brief.inversion_distances):
        susp_types = frozenset({"7-6", "2-3"})
    if cs_km_degrees is not None and cs_km_durations is not None:
        # Build hybrid rhythms: kopfmotiv durations + body durations
        km_total_dur: Fraction = sum(cs_km_durations)
        body_dur: Fraction = sum(subject_durations) - km_total_dur
        if body_dur > Fraction(0):
            bl_val: Fraction = bar_length(metre=brief.metre)
            cs_npb: tuple[int, int] = _complementary_notes_per_bar(
                notes_per_bar=brief.notes_per_bar,
            )
            body_rhythms: list[list[Fraction]] = enumerate_rhythm_patterns(
                zone_duration=body_dur,
                metre=brief.metre,
                zone_onset=km_total_dur,
                zone="fortspinnung",
                notes_per_bar=cs_npb,
                bl=bl_val,
            )
            for body_rhythm in body_rhythms[:CS_RHYTHM_CANDIDATES_MAX]:
                full_rhythm: list[Fraction] = cs_km_durations + body_rhythm
                cs_strong, cs_weak = classify_beats(
                    durations=full_rhythm,
                    zone_onset=Fraction(0),
                    metre=brief.metre,
                )
                ctx: SolverContext = SolverContext(
                    mode=brief.mode,
                    metre=brief.metre,
                    harmonic_slots=harmonic_slots,
                    inversion_distances=brief.inversion_distances,
                    durations=full_rhythm,
                    zone_onset=Fraction(0),
                    strong_indices=cs_strong,
                    weak_indices=cs_weak,
                    fixed_voices=fixed_voices,
                    kopfmotiv_intervals=None,
                    zone_tag="cs_fortspinnung",
                    closing_degrees=None,
                    tonic_max_recurrence=99,
                    max_leap_diatonic=max_leap_diatonic,
                    contour="mixed",
                    ascending_bias=0.5,
                    objective_weights=cs_weights,
                    time_limit_ms=SOLVER_TIME_LIMIT_MS,
                    allow_suspensions=True,
                    suspension_types=susp_types,
                    prefix_degrees=cs_km_degrees,
                )
                result: list[int] | None = solve_pitch_sequence(ctx=ctx)
                if result is not None:
                    return (result, full_rhythm, cs_transform)
    # Fallback: pure CP-SAT CS generation (entire duration)
    fallback: tuple[list[int], list[Fraction]] | None = _solve_best_cs_safe(
        brief=brief,
        fixed_voices=fixed_voices,
        harmonic_slots=harmonic_slots,
        zone_duration=sum(subject_durations),
        zone_onset=Fraction(0),
        objective_weights=cs_weights,
        max_leap_diatonic=max_leap_diatonic,
        rng=rng,
        zone_tag="cs_fortspinnung",
        allow_suspensions=True,
        suspension_types=susp_types,
    )
    if fallback is None:
        return None
    return (fallback[0], fallback[1], "cp_sat_fallback")


def _has_junction_parallel(
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    inversion_distances: list[int],
    metre: tuple[int, int],
) -> bool:
    """Check if the full CS has parallel fifths/octaves with the subject."""
    from src.subject_generator.sg_harmony import (
        combined_safe_intervals as _csi,
        degree_distance as _dd,
    )
    from src.subject_generator.sg_metre import (
        build_onset_list as _bol,
        degree_sounding_at as _dsa,
        is_strong_beat_onset as _isb,
    )
    cs_onsets: list[Fraction] = _bol(durations=cs_durations)
    subj_onsets: list[Fraction] = _bol(durations=subject_durations)
    prev_subj_deg: int | None = None
    prev_cs_deg: int | None = None
    prev_interval: int | None = None
    for i, onset in enumerate(cs_onsets):
        if not _isb(onset=onset, metre=metre):
            continue
        subj_deg: int = _dsa(position=onset, onsets=subj_onsets, degrees=subject_degrees)
        interval: int = (subj_deg - cs_degrees[i]) % 7
        if prev_interval is not None and prev_subj_deg is not None and prev_cs_deg is not None:
            if interval == prev_interval and interval in (0, 4):
                s_dir: int = _dd(d1=prev_subj_deg, d2=subj_deg)
                c_dir: int = _dd(d1=prev_cs_deg, d2=cs_degrees[i])
                if s_dir != 0 and c_dir != 0 and (s_dir > 0) == (c_dir > 0):
                    return True
        prev_interval = interval
        prev_subj_deg = subj_deg
        prev_cs_deg = cs_degrees[i]
    return False


def _extract_km_intervals(
    degrees: tuple[int, ...],
) -> tuple[int, ...]:
    """Extract the interval pattern from a Kopfmotiv degree sequence."""
    raw: list[int] = [
        degrees[i + 1] - degrees[i] for i in range(len(degrees) - 1)
    ]
    return tuple(
        s - 7 if s > 3 else s + 7 if s < -3 else s for s in raw
    )


def _semitones_to_diatonic_leap(
    max_leap_semitones: int,
) -> int:
    """Approximate conversion from semitone leap limit to diatonic steps."""
    if max_leap_semitones <= 2:
        return 1
    if max_leap_semitones <= 4:
        return 2
    if max_leap_semitones <= 5:
        return 3
    if max_leap_semitones <= 7:
        return 4
    if max_leap_semitones <= 9:
        return 5
    return 6


def _solve_best_cs_safe(
    brief: ResolvedBrief,
    fixed_voices: list[FixedVoice],
    harmonic_slots: list[str],
    zone_duration: Fraction,
    zone_onset: Fraction,
    objective_weights: ObjectiveWeights,
    max_leap_diatonic: int,
    rng: random.Random,
    zone_tag: str = "cs",
    allow_suspensions: bool = False,
    suspension_types: frozenset[str] = frozenset(),
    prefix_degrees: list[int] | None = None,
) -> tuple[list[int], list[Fraction]] | None:
    """Find the best CS (rhythm, pitch) combination. Return None if infeasible.

    When prefix_degrees is provided, the first len(prefix_degrees) notes of any
    rhythm pattern that has enough notes will be fixed to those degrees. This allows
    the solver to see the kopfmotiv-body junction and avoid parallels there.
    """
    cs_npb: tuple[int, int] = _complementary_notes_per_bar(
        notes_per_bar=brief.notes_per_bar,
    )
    bl: Fraction = bar_length(metre=brief.metre)
    cs_rhythms: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=zone_duration,
        metre=brief.metre,
        zone_onset=zone_onset,
        zone="fortspinnung",
        notes_per_bar=cs_npb,
        bl=bl,
    )
    # Also include patterns at the subject's own density for variety.
    seen: set[tuple[Fraction, ...]] = {tuple(p) for p in cs_rhythms}
    extra: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=zone_duration,
        metre=brief.metre,
        zone_onset=zone_onset,
        zone="fortspinnung",
        notes_per_bar=brief.notes_per_bar,
        bl=bl,
    )
    for p in extra:
        key: tuple[Fraction, ...] = tuple(p)
        if key not in seen:
            seen.add(key)
            cs_rhythms.append(p)
    if not cs_rhythms:
        return None
    # Pre-filter by rhythmic complementarity.
    total_enumerated: int = len(cs_rhythms)
    fixed_dur_lists: list[list[Fraction]] = [fv.durations for fv in fixed_voices]
    cs_rhythms.sort(
        key=lambda r: score_rhythmic_complementarity(
            fixed_durations=fixed_dur_lists,
            cs_durations=r,
            zone_onset=zone_onset,
        ),
        reverse=True,
    )
    cs_rhythms = cs_rhythms[:CS_RHYTHM_CANDIDATES_MAX]
    _logger.info(
        "CS rhythms: %d enumerated, %d after complementarity filter",
        total_enumerated,
        len(cs_rhythms),
    )
    best_result: tuple[list[int], list[Fraction]] | None = None
    best_score: int = -1
    for cs_rhythm in cs_rhythms:
        cs_strong, cs_weak = classify_beats(
            durations=cs_rhythm,
            zone_onset=zone_onset,
            metre=brief.metre,
        )
        # Only use prefix_degrees if the rhythm has enough notes
        effective_prefix: list[int] | None = None
        if prefix_degrees is not None and len(cs_rhythm) >= len(prefix_degrees):
            effective_prefix = prefix_degrees
        ctx: SolverContext = SolverContext(
            mode=brief.mode,
            metre=brief.metre,
            harmonic_slots=harmonic_slots,
            inversion_distances=brief.inversion_distances,
            durations=cs_rhythm,
            zone_onset=zone_onset,
            strong_indices=cs_strong,
            weak_indices=cs_weak,
            fixed_voices=fixed_voices,
            kopfmotiv_intervals=None,
            zone_tag=zone_tag,
            closing_degrees=None,
            tonic_max_recurrence=99,
            max_leap_diatonic=max_leap_diatonic,
            contour="mixed",
            ascending_bias=0.5,
            objective_weights=objective_weights,
            time_limit_ms=SOLVER_TIME_LIMIT_MS,
            allow_suspensions=allow_suspensions,
            suspension_types=suspension_types,
            prefix_degrees=effective_prefix,
        )
        result: list[int] | None = solve_pitch_sequence(ctx=ctx)
        if result is not None:
            score: int = sum(
                1 for i in range(1, len(result)) if result[i] != result[i - 1]
            )
            if score > best_score:
                best_score = score
                best_result = (result, cs_rhythm)
    return best_result
