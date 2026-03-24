"""CP-SAT subject generation pipeline — orchestration only."""

import logging
import random
from fractions import Fraction

from src.answer_generator import generate_answer
from src.domain import (
    CellTables,
    ContinuationCandidate,
    GeneratedSubjectPair,
    ResolvedBrief,
    SubjectZones,
)
from src.subject_generator.cell_tables import build_cell_tables
from src.subject_generator.cells import (
    CellCatalogue,
    build_cell_catalogue,
)
from src.subject_generator.codetta import generate_codetta
from src.subject_generator.constants import (
    ASCENDING_BONUS,
    CONTRARY_MOTION_BONUS,
    FIGURE_WEIGHT,
    KOPFMOTIV_TOP_K,
    LEAP_BONUS,
    OBLIQUE_MOTION_BONUS,
    OSCILLATION_PENALTY,
    SEED_COUNT,
    SPAN_BONUS,
    SPAN_EXCESS_PENALTY,
    SPAN_SOFT_LIMIT,
    SUBJECT_MAX_SPAN_DIATONIC,
)
from src.subject_generator.continuation import (
    _semitones_to_diatonic_leap,
    search_continuations,
)
from src.subject_generator.countersubject import generate_countersubject
from src.subject_generator.harmony import (
    compute_pitch_levels,
)
from src.subject_generator.kopfmotiv import search_kopfmotiv
from src.subject_generator.layer1_harmony import build_harmonic_skeleton
from src.subject_generator.metre import bar_length, build_onset_list
from src.subject_generator.objective import (
    PairQualityScore,
    score_pair_quality,
)
from src.subject_generator.rhythm_enum import (
    _has_duration_run,
    enumerate_km_rhythm_patterns,
)
from src.subject_generator.solver import (
    FixedVoice,
    ObjectiveWeights,
)
from src.subject_generator.zones import compute_zone_boundaries


_logger: logging.Logger = logging.getLogger(__name__)

KADENZ_CLOSING_DEGREES_MAJOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MINOR: frozenset[int] = frozenset({2, 5})
KADENZ_CLOSING_DEGREES_MODULATING: frozenset[int] = frozenset({1})

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate(
    brief: ResolvedBrief,
) -> GeneratedSubjectPair:
    """Orchestrate the full CP-SAT subject generation pipeline.

    Returns the first subject that passes all gates.  For variety,
    callers should use different seeds rather than requesting multiple
    results from a single seed.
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

def _generate_single_seed(
    brief: ResolvedBrief,
    seed: int,
) -> GeneratedSubjectPair | None:
    """Run the full pipeline for one seed.

    Returns the first subject that passes all downstream gates, or None.
    """
    rng: random.Random = random.Random(seed)
    bl: Fraction = bar_length(metre=brief.metre)
    length_bars: int = rng.randint(
        brief.subject_length_bars[0],
        brief.subject_length_bars[1],
    )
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
    )
    _logger.debug("kopfmotiv rhythm patterns: %d", len(km_patterns))
    if len(km_patterns) == 0:
        _logger.warning("No Kopfmotiv rhythm patterns for seed %d", seed)
        return None
    kopfmotiv_candidates = search_kopfmotiv(
        brief=brief,
        harmonic_slots=harmonic_slots,
        rhythm_patterns=km_patterns,
        rng=rng,
    )
    if len(kopfmotiv_candidates) == 0:
        _logger.warning("No valid Kopfmotiv candidates for seed %d", seed)
        return None
    kopfmotiv_candidates = kopfmotiv_candidates[:KOPFMOTIV_TOP_K]
    _logger.debug("kopfmotiv candidates: %d", len(kopfmotiv_candidates))
    for i, km in enumerate(kopfmotiv_candidates):
        _logger.debug("  [%d] deg=%s dur=%s score=%.4f",
                       i, km.degrees, [float(d) for d in km.durations],
                       km.score)

    # Shared setup for Phase 3.
    span_bonus: int = SPAN_BONUS if brief.genre != "invention" else 0
    objective_weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=FIGURE_WEIGHT,
        oscillation_penalty=OSCILLATION_PENALTY,
        ascending_bonus=ASCENDING_BONUS,
        contrary_motion_bonus=CONTRARY_MOTION_BONUS,
        oblique_motion_bonus=OBLIQUE_MOTION_BONUS,
        span_bonus=span_bonus,
        leap_bonus=LEAP_BONUS,
        span_excess_penalty=SPAN_EXCESS_PENALTY,
        span_soft_limit=SPAN_SOFT_LIMIT,
    )
    closing_degrees: frozenset[int] = (
        KADENZ_CLOSING_DEGREES_MODULATING if brief.subject_modulates
        else KADENZ_CLOSING_DEGREES_MAJOR if brief.mode == "major"
        else KADENZ_CLOSING_DEGREES_MINOR
    )
    max_leap_diatonic: int = _semitones_to_diatonic_leap(
        max_leap_semitones=brief.interval_vocabulary.max_leap_semitones,
    )

    # Phase 3+: Continuation search interleaved with CS/answer/cell-table
    # processing.  The generator yields candidates in score-ranked order;
    # we return the first subject that passes all downstream gates.
    for cand in search_continuations(
        kopfmotiv_candidates=kopfmotiv_candidates,
        brief=brief,
        harmonic_slots=harmonic_slots,
        rng=rng,
        objective_weights=objective_weights,
        closing_degrees=closing_degrees,
        max_leap_diatonic=max_leap_diatonic,
        max_span_diatonic=SUBJECT_MAX_SPAN_DIATONIC,
        total_dur=total_dur,
    ):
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
            continue
        subject_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
        fixed_subject: FixedVoice = FixedVoice(
            degrees=subject_degrees,
            durations=subject_durations,
            onsets=subject_onsets,
            distance=brief.inversion_distances[0],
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
        # Phase 4b: CS1 generation against subject only (no answer constraint).
        cs1_gen: tuple[list[int], list[Fraction], str] | None = generate_countersubject(
            brief=brief,
            subject_degrees=subject_degrees,
            subject_durations=subject_durations,
            km_degrees=cand.km_degrees,
            km_durations=cand.km_durations,
            fixed_voices=[fixed_subject],
            harmonic_slots=harmonic_slots,
            objective_weights=objective_weights,
            max_leap_diatonic=max_leap_diatonic,
            rng=rng,
            zones=zones,
            stretto_offset=cand.km_stretto_offset,
        )
        if cs1_gen is None:
            _logger.debug("  CS1 infeasible for subject %s, skipping", cand.km_degrees)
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
            continue
        if brief.genre == "invention" and pair_score.sequenceable_levels == 0:
            _logger.debug(
                "  REJECTED: seq=0 unusable for invention, subject %s",
                cand.km_degrees,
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
            cs2_gen: tuple[list[int], list[Fraction], str] | None = generate_countersubject(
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
                cs2_degrees, cs2_durations, cs2_transform = cs2_gen
                catalogue = build_cell_catalogue(
                    subject_degrees=subject_degrees,
                    subject_durations=subject_durations,
                    cs_degrees=cs1_degrees,
                    cs_durations=cs1_durations,
                    answer_degrees=cs2_degrees,
                    answer_durations=cs2_durations,
                    zone_boundaries=zone_bounds,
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
                continue
        _logger.info("Seed %d: subject passed all gates", seed)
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
            subject_pitch_levels=compute_pitch_levels(degrees=subject_degrees),
            cs1_pitch_levels=compute_pitch_levels(degrees=cs1_degrees),
            cs2_pitch_levels=(
                compute_pitch_levels(degrees=cs2_degrees)
                if cs2_degrees is not None else None
            ),
            zones=zones,
            home_key=brief.home_key,
            metre=brief.metre,
            stretto_offset=cand.km_stretto_offset,
            cs1_transform=cs1_transform,
            cs2_transform=cs2_transform,
            cell_catalogue=catalogue,
            cell_tables=tables,
        )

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
