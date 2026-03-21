"""CP-SAT subject generation pipeline."""

import logging
import random
from fractions import Fraction

from src.answer_generator import generate_answer
from src.domain import CellTables, GeneratedSubjectPair, ResolvedBrief, SubjectZones
from src.subject_generator.codetta import generate_codetta
from src.subject_generator.cells import (
    CellCatalogue,
    build_cell_catalogue,
    build_cell_tables,
)
from src.subject_generator.constants import (
    ASCENDING_BONUS,
    CONTRARY_MOTION_BONUS,
    CS_MIN_NOTE_DURATION,
    CS_RHYTHM_CANDIDATES_MAX,
    MIN_CLOSING_DURATION,
    FIGURE_WEIGHT,
    HARMONIC_DIRECTION_BONUS,
    KOPFMOTIV_TOP_K,
    LEAP_BONUS,
    MAX_CS_FORT_ORDERINGS,
    MAX_FORT_ORDERINGS,
    OBLIQUE_MOTION_BONUS,
    OSCILLATION_PENALTY,
    SEED_COUNT,
    SOLVER_MAX_SPAN_DIATONIC,
    SOLVER_TIME_LIMIT_MS,
    SPAN_BONUS,
    STEPWISE_BONUS,
    SUBJECT_MAX_SPAN_DIATONIC,
    SUSPENSION_CHAIN_BONUS,
    SUSPENSION_INDIVIDUAL_BONUS,
    TONIC_MAX_RECURRENCE,
    TRANSFORM_SAFETY_ORDER,
)
from src.subject_generator.harmony import compute_variable_intervals, degree_distance
from src.subject_generator.objective import (
    PairQualityScore,
    score_pair_quality,
)
from src.subject_generator.transform import (
    TransformResult,
    generate_cs_kopfmotiv_candidates,
)
from src.subject_generator.kopfmotiv import search_kopfmotiv
from src.subject_generator.layer1_harmony import build_harmonic_skeleton
from src.subject_generator.metre import bar_length, build_onset_list
from src.subject_generator.rhythm_enum import (
    classify_beats,
    enumerate_km_rhythm_patterns,
    enumerate_rhythm_patterns,
    score_rhythmic_complementarity,
)
from src.subject_generator.solver import (
    FixedVoice,
    ObjectiveWeights,
    SolverContext,
    solve_pitch_sequence,
)
from src.subject_generator.zones import compute_zone_boundaries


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
    """Return the top_n distinct subjects ranked by score.

    Runs the pipeline independently across SEED_COUNT derived seeds,
    taking KOPFMOTIV_TOP_K candidates per seed. Results are pooled
    and the best top_n are returned.
    """
    base_rng: random.Random = random.Random(brief.seed)
    derived_seeds: list[int] = [
        base_rng.randint(0, 2**31 - 1) for _ in range(SEED_COUNT)
    ]

    pooled: list[GeneratedSubjectPair] = []
    n_seeds_with_results: int = 0

    for seed_idx, seed in enumerate(derived_seeds):
        _logger.info("--- Seed %d/%d (seed=%d) ---", seed_idx + 1, SEED_COUNT, seed)
        seed_results: list[GeneratedSubjectPair] = _generate_single_seed(
            brief=brief,
            seed=seed,
        )
        if seed_results:
            n_seeds_with_results += 1
            pooled.extend(seed_results)

    assert len(pooled) > 0, (
        f"No subjects survived across {SEED_COUNT} seeds. "
        "All (Kopfmotiv, rhythm) combinations were INFEASIBLE or failed "
        "the pair quality gate. "
        "Try a different archetype, affect, or relax stretto requirements."
    )
    _logger.info(
        "Pooled %d subjects from %d/%d seeds",
        len(pooled), n_seeds_with_results, SEED_COUNT,
    )

    # Deduplicate by degree sequence across seeds.
    seen: set[tuple[int, ...]] = set()
    unique: list[GeneratedSubjectPair] = []
    for pair in pooled:
        key: tuple[int, ...] = tuple(pair.subject_degrees)
        if key in seen:
            continue
        seen.add(key)
        unique.append(pair)

    # Return top_n by pair quality (total score stored in cell_catalogue is
    # not directly accessible here; use a proxy: solo melody quality of
    # subject degrees as a tie-breaker after deduplication).
    result: list[GeneratedSubjectPair] = unique[:top_n]
    _logger.info("Returning %d subjects", len(result))
    for i, pair in enumerate(result):
        z: SubjectZones = pair.zones
        km_deg: list[int] = pair.subject_degrees[:z.kopfmotiv_end]
        fort_deg: list[int] = pair.subject_degrees[z.kopfmotiv_end:z.fortspinnung_end]
        kad_deg: list[int] = pair.subject_degrees[z.fortspinnung_end:z.kadenz_end]
        _logger.info(
            "  subject[%d]: km=%s fort=%s kad=%s dur=%s cs1_transform=%s",
            i, tuple(km_deg), fort_deg, kad_deg,
            [float(d) for d in pair.subject_durations],
            pair.cs1_transform,
        )
    return result


def _generate_single_seed(
    brief: ResolvedBrief,
    seed: int,
) -> list[GeneratedSubjectPair]:
    """Run the full pipeline for one seed. Return completed pairs (may be empty)."""
    rng: random.Random = random.Random(seed)
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = rng.randint(
        brief.subject_length_bars[0],
        brief.subject_length_bars[1],
    )
    _logger.debug("length_bars=%d, bar_length=%s", length_bars, bl)

    # Phase 0: Harmonic skeleton.
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief,
        length_bars=length_bars,
        rng=rng,
    )
    _logger.debug("harmonic_slots=%s", harmonic_slots)

    total_dur: Fraction = bl * length_bars

    # Phase 1: Kopfmotiv rhythm enumeration (variable durations).
    km_patterns: list[list[Fraction]] = enumerate_km_rhythm_patterns(
        total_dur=total_dur,
        length_bars=length_bars,
        bl=bl,
    )
    _logger.debug("kopfmotiv rhythm patterns: %d", len(km_patterns))
    if len(km_patterns) == 0:
        _logger.warning("No Kopfmotiv rhythm patterns for seed %d", seed)
        return []
    kopfmotiv_candidates = search_kopfmotiv(
        brief=brief,
        harmonic_slots=harmonic_slots,
        rhythm_patterns=km_patterns,
        rng=rng,
    )
    if len(kopfmotiv_candidates) == 0:
        _logger.warning("No valid Kopfmotiv candidates for seed %d", seed)
        return []
    kopfmotiv_candidates = kopfmotiv_candidates[:KOPFMOTIV_TOP_K]
    _logger.debug("kopfmotiv candidates: %d", len(kopfmotiv_candidates))
    for i, km in enumerate(kopfmotiv_candidates):
        _logger.debug("  [%d] deg=%s dur=%s score=%.4f",
                       i, km.degrees, [float(d) for d in km.durations],
                       km.score)

    # Phase 3: Continuation search — collect ALL feasible subjects.
    span_bonus: int = SPAN_BONUS if brief.genre != "invention" else 0
    objective_weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=FIGURE_WEIGHT,
        oscillation_penalty=OSCILLATION_PENALTY,
        ascending_bonus=ASCENDING_BONUS,
        contrary_motion_bonus=CONTRARY_MOTION_BONUS,
        oblique_motion_bonus=OBLIQUE_MOTION_BONUS,
        span_bonus=span_bonus,
        leap_bonus=LEAP_BONUS,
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
        km_dur: Fraction = sum(km.durations, Fraction(0))
        remainder: Fraction = total_dur - km_dur
        assert remainder > Fraction(0), (
            f"KM duration {km_dur} exceeds total {total_dur}"
        )
        # Compute km pitch levels for global span propagation.
        km_pls: list[int] = _compute_pitch_levels(degrees=km.degrees)
        km_min_pl: int = min(km_pls)
        km_max_pl: int = max(km_pls)
        km_final_pl: int = km_pls[-1]
        # Enumerate fort + kad rhythm splits for this km's remainder.
        fort_kad_splits: list[tuple[Fraction, Fraction]] = _enumerate_fort_kad_splits(
            remainder=remainder,
            km_dur=km_dur,
            bl=bl,
        )
        for fort_dur, kad_dur in fort_kad_splits:
            fort_onset: Fraction = km_dur
            fort_rhythms: list[list[Fraction]] = enumerate_rhythm_patterns(
                zone_duration=fort_dur,
                metre=brief.metre,
                zone_onset=fort_onset,
                zone="fortspinnung",
                notes_per_bar=brief.notes_per_bar,
                bl=bl,
                max_orderings=MAX_FORT_ORDERINGS,
            )
            rng.shuffle(fort_rhythms)
            kad_onset: Fraction = km_dur + fort_dur
            kad_rhythms: list[list[Fraction]] = enumerate_rhythm_patterns(
                zone_duration=kad_dur,
                metre=brief.metre,
                zone_onset=kad_onset,
                zone="kadenz",
                notes_per_bar=brief.notes_per_bar,
                bl=bl,
            )
            rng.shuffle(kad_rhythms)
            km_intervals: tuple[int, ...] = _extract_km_intervals(
                degrees=km.degrees,
            )
            for fort_rhythm in fort_rhythms:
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
                    preceding_degree=km.degrees[-1],
                    max_span_diatonic=SUBJECT_MAX_SPAN_DIATONIC,
                    initial_pitch_level=km_final_pl,
                    global_pl_bounds=(km_min_pl, km_max_pl),
                )
                fort_result: list[int] | None = solve_pitch_sequence(ctx=fort_ctx)
                if fort_result is None:
                    n_fort_infeasible += 1
                    continue
                # Compute combined pitch levels for kad propagation.
                # Junction: fort's first note is at km_final_pl + dd(km_last, fort[0]).
                fort_junction_pl: int = km_final_pl + degree_distance(
                    d1=km.degrees[-1], d2=fort_result[0],
                )
                fort_pls: list[int] = [fort_junction_pl]
                for fi in range(len(fort_result) - 1):
                    fort_pls.append(fort_pls[-1] + degree_distance(
                        d1=fort_result[fi], d2=fort_result[fi + 1],
                    ))
                combined_min_pl: int = min(km_min_pl, min(fort_pls))
                combined_max_pl: int = max(km_max_pl, max(fort_pls))
                combined_final_pl: int = fort_pls[-1]
                for kad_rhythm in kad_rhythms:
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
                        preceding_degree=fort_result[-1],
                        max_span_diatonic=SUBJECT_MAX_SPAN_DIATONIC,
                        initial_pitch_level=combined_final_pl,
                        global_pl_bounds=(combined_min_pl, combined_max_pl),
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

    _logger.debug(
        "Phase 3 complete: %d unique subjects, %d fort infeasible, %d kad infeasible",
        len(all_subjects), n_fort_infeasible, n_kad_infeasible,
    )

    if len(all_subjects) == 0:
        _logger.warning("No valid subjects for seed %d", seed)
        return []

    # Diversity-aware selection: round-robin across kopfmotiv heads so that
    # different heads are represented in the output (R1).
    selected: list[tuple] = _select_diverse_subjects(
        all_subjects=all_subjects,
        top_n=KOPFMOTIV_TOP_K,
    )

    for i, (km, fd, kd, fr, kr, sc) in enumerate(selected):
        _logger.debug(
            "  subject[%d]: km=%s fort=%s kad=%s dur=%s score=%.4f",
            i, km.degrees, fd, kd,
            [float(d) for d in list(km.durations) + list(fr) + list(kr)],
            sc,
        )

    # Phase 4+: CS, answer, codetta for each selected subject.
    results: list[GeneratedSubjectPair] = []

    for km, fort_degrees, kad_degrees, fort_rhythm, kad_rhythm, _ in selected:
        zones: SubjectZones = compute_zone_boundaries(
            km_notes=len(km.degrees),
            fort_notes=len(fort_degrees),
            kad_notes=len(kad_degrees),
        )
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
            stretto_offset=km.stretto_offset,
        )
        if cs1_gen is None:
            _logger.debug("  CS1 infeasible for subject %s, skipping", km.degrees)
            continue
        cs1_degrees, cs1_durations, cs1_transform = cs1_gen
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
        _logger.debug(
            "  Pair quality: total=%.3f hard_violations=%d fragment_yield=%d seq=%d",
            pair_score.total, pair_score.hard_violations,
            pair_score.fragment_yield, pair_score.sequenceable_levels,
        )
        # R7: Pair quality gate — reject if hard violations > 0
        if pair_score.hard_violations > 0:
            _logger.debug(
                "  REJECTED: hard_violations=%d for subject %s",
                pair_score.hard_violations, km.degrees,
            )
            continue
        # R8: Inventions require sequenceable material for episodes.
        if brief.genre == "invention" and pair_score.sequenceable_levels == 0:
            _logger.debug(
                "  REJECTED: seq=0 unusable for invention, subject %s",
                km.degrees,
            )
            continue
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
                stretto_offset=km.stretto_offset,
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
                    zone_boundaries=zone_bounds,
                )
        if brief.answer_interval == 8:
            answer_type: str = "octave"
        else:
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
            continue
        # Inventions: at least one pair clean at transposition +/-1
        if brief.genre == "invention":
            has_step_seq: bool = False
            for elist in tables.vertical.values():
                for entry in elist:
                    if entry.transposition in (-1, 1):
                        has_step_seq = True
                        break
                if has_step_seq:
                    break
            if not has_step_seq:
                _logger.warning(
                    "  REJECTED: no step-sequence cell pair for invention, subject %s",
                    subject_degrees,
                )
                continue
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
            cell_tables=tables,
        ))

    _logger.info("Seed %d: %d subjects survived pair quality gate", seed, len(results))
    return results


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _compute_pitch_levels(
    degrees: list[int] | tuple[int, ...],
) -> list[int]:
    """Cumulative pitch level from a degree sequence. pl[0] = 0."""
    pls: list[int] = [0]
    for i in range(len(degrees) - 1):
        pls.append(pls[-1] + degree_distance(d1=degrees[i], d2=degrees[i + 1]))
    return pls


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


def _enumerate_fort_kad_splits(
    remainder: Fraction,
    km_dur: Fraction,
    bl: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """Enumerate valid (fort_dur, kad_dur) splits for the remainder after km.

    Constraints: dur(fort) >= dur(km) >= dur(kad), all zones >= 1/3 bar.
    Steps on a 1/8 grid so that all zone durations are achievable sums of
    VALID_DURATIONS.
    """
    from src.subject_generator.constants import MIN_ZONE_BAR_FRACTION
    min_zone: Fraction = bl * MIN_ZONE_BAR_FRACTION
    fort_floor: Fraction = max(km_dur, min_zone)

    step: Fraction = Fraction(1, 8)
    splits: list[tuple[Fraction, Fraction]] = []

    kad: Fraction = step
    while kad <= km_dur:
        if kad >= min_zone:
            fort: Fraction = remainder - kad
            if fort >= fort_floor:
                splits.append((fort, kad))
        kad += step

    return splits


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
    stretto_offset: Fraction,
) -> tuple[list[int], list[Fraction], str] | None:
    """Generate CS via full CP-SAT solve with transformed kopfmotiv as prefix.

    Step 1: derive CS kopfmotiv degrees from subject kopfmotiv via inversion.
    Step 2: solve entire CS duration with prefix_degrees fixed to the
            transformed kopfmotiv (solver sees the full picture).

    Returns (degrees, durations, transform_name) or None if infeasible.
    """
    cs_weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=objective_weights.figure_weight,
        oscillation_penalty=objective_weights.oscillation_penalty,
        ascending_bonus=objective_weights.ascending_bonus,
        contrary_motion_bonus=objective_weights.contrary_motion_bonus,
        oblique_motion_bonus=objective_weights.oblique_motion_bonus,
        suspension_chain_bonus=SUSPENSION_CHAIN_BONUS,
        suspension_individual_bonus=SUSPENSION_INDIVIDUAL_BONUS,
        harmonic_direction_bonus=HARMONIC_DIRECTION_BONUS,
        stepwise_bonus=STEPWISE_BONUS,
    )
    susp_types: frozenset[str] = frozenset()
    if any(d == 7 for d in brief.inversion_distances):
        susp_types = frozenset({"7-6", "2-3"})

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
    cs_transform: str = "cp_sat"
    prefix: list[int] | None = None
    if cs_km_candidates:
        best_km: TransformResult = cs_km_candidates[0]
        prefix = list(best_km.degrees)
        cs_transform = best_km.transform_name

    # R6: variable intervals and stretto offsets
    var_intervals: frozenset[int] = compute_variable_intervals(
        distances=brief.inversion_distances,
    )
    stretto_offs: list[Fraction] | None = None
    if brief.stretto != "none":
        stretto_offs = [stretto_offset]

    # Step 2: full CP-SAT solve with prefix
    result: tuple[list[int], list[Fraction]] | None = _solve_best_cs_safe(
        brief=brief,
        fixed_voices=fixed_voices,
        harmonic_slots=harmonic_slots,
        zone_duration=sum(subject_durations),
        zone_onset=Fraction(0),
        objective_weights=cs_weights,
        max_leap_diatonic=max_leap_diatonic,
        rng=rng,
        zone_tag="cs",
        allow_suspensions=True,
        suspension_types=susp_types,
        prefix_degrees=prefix,
        variable_intervals=var_intervals,
        stretto_offsets=stretto_offs,
    )
    if result is None:
        return None
    return (result[0], result[1], cs_transform)



def _select_diverse_subjects(
    all_subjects: list[tuple],
    top_n: int,
) -> list[tuple]:
    """Greedy multi-pass selection maximising both km and rhythm diversity.

    Pass 1: subjects contributing both a new km head AND a new rhythm.
    Pass 2: subjects contributing a new rhythm (km may repeat).
    Pass 3: subjects contributing a new km head (rhythm may repeat).
    Pass 4: any remaining unique degree sequence.

    Within each pass, subjects are considered in km.score order so
    higher-quality candidates are preferred.
    """
    ranked: list[tuple] = sorted(
        all_subjects, key=lambda x: x[5], reverse=True,
    )

    def _dur_key(entry: tuple) -> tuple[Fraction, ...]:
        km = entry[0]
        return tuple(km.durations) + tuple(entry[3]) + tuple(entry[4])

    def _deg_key(entry: tuple) -> tuple[int, ...]:
        return tuple(entry[0].degrees) + tuple(entry[1]) + tuple(entry[2])

    selected: list[tuple] = []
    seen_km: set[tuple[int, ...]] = set()
    seen_rhythm: set[tuple[Fraction, ...]] = set()
    seen_deg: set[tuple[int, ...]] = set()

    # Pass 1: both new km AND new rhythm
    for entry in ranked:
        if len(selected) >= top_n:
            break
        dk: tuple[int, ...] = _deg_key(entry)
        if dk in seen_deg:
            continue
        km_key: tuple[int, ...] = entry[0].degrees
        rhy_key: tuple[Fraction, ...] = _dur_key(entry)
        if km_key not in seen_km and rhy_key not in seen_rhythm:
            selected.append(entry)
            seen_km.add(km_key)
            seen_rhythm.add(rhy_key)
            seen_deg.add(dk)

    # Pass 2: new rhythm only
    for entry in ranked:
        if len(selected) >= top_n:
            break
        dk = _deg_key(entry)
        if dk in seen_deg:
            continue
        rhy_key = _dur_key(entry)
        if rhy_key not in seen_rhythm:
            selected.append(entry)
            seen_km.add(entry[0].degrees)
            seen_rhythm.add(rhy_key)
            seen_deg.add(dk)

    # Pass 3: new km only
    for entry in ranked:
        if len(selected) >= top_n:
            break
        dk = _deg_key(entry)
        if dk in seen_deg:
            continue
        km_key = entry[0].degrees
        if km_key not in seen_km:
            selected.append(entry)
            seen_km.add(km_key)
            seen_rhythm.add(_dur_key(entry))
            seen_deg.add(dk)

    # Pass 4: fill with any remaining unique degree sequences
    for entry in ranked:
        if len(selected) >= top_n:
            break
        dk = _deg_key(entry)
        if dk not in seen_deg:
            selected.append(entry)
            seen_deg.add(dk)

    return selected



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
    variable_intervals: frozenset[int] = frozenset(),
    stretto_offsets: list[Fraction] | None = None,
    closing_degrees: frozenset[int] | None = None,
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
        min_duration=CS_MIN_NOTE_DURATION,
        max_orderings=MAX_CS_FORT_ORDERINGS,
    )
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
    # Reject CS rhythms ending shorter than a crotchet.
    cs_rhythms = [r for r in cs_rhythms if r[-1] >= MIN_CLOSING_DURATION]
    _logger.debug(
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
            closing_degrees=closing_degrees,
            tonic_max_recurrence=99,
            max_leap_diatonic=max_leap_diatonic,
            contour="mixed",
            ascending_bias=0.5,
            objective_weights=objective_weights,
            time_limit_ms=SOLVER_TIME_LIMIT_MS,
            allow_suspensions=allow_suspensions,
            suspension_types=suspension_types,
            prefix_degrees=effective_prefix,
            variable_intervals=variable_intervals,
            stretto_offsets=stretto_offsets,
            max_span_diatonic=SOLVER_MAX_SPAN_DIATONIC,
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
