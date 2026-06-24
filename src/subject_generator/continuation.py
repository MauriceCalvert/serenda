"""Phase 3: Continuation search — fort/kad enumeration and diversity selection."""

import logging
import random
from collections.abc import Iterator
from fractions import Fraction

from common.domain import ContinuationCandidate, ResolvedBrief
from subject_generator.sg_constants import (
    MAX_FORT_ORDERINGS,
    MIN_ZONE_BAR_FRACTION,
    PHASE3_SUBJECT_CAP,
    SOLVER_TIME_LIMIT_MS,
    TONIC_MAX_RECURRENCE,
)
from subject_generator.metre import bar_length
from subject_generator.objective import KopfmotivCandidate
from subject_generator.rhythm_enum import (
    classify_beats,
    enumerate_rhythm_patterns,
)
from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    MelodicSpec,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
    solve_pitch_sequence,
)

__all__ = ["search_continuations"]


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def search_continuations(
    kopfmotiv_candidates: list[KopfmotivCandidate],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rng: random.Random,
    objective_weights: ObjectiveWeights,
    closing_degrees: frozenset[int],
    max_leap_diatonic: int,
    max_span_diatonic: int,
    total_dur: Fraction,
) -> Iterator[ContinuationCandidate]:
    """Lazily yield feasible subject continuations (fort + kad) across kopfmotiv candidates.

    Yields ContinuationCandidates in score-ranked order so the caller can
    stop early once enough subjects pass downstream gates.
    """
    bl: Fraction = bar_length(metre=brief.metre)

    seen_degree_seqs: set[tuple[int, ...]] = set()
    n_fort_infeasible: int = 0
    n_kad_infeasible: int = 0
    n_yielded: int = 0

    # Budget: distribute solver calls evenly across (km, split) strata.
    n_strata: int = 0
    for km in kopfmotiv_candidates:
        km_dur_est: Fraction = sum(km.durations, Fraction(0))
        n_strata += len(_enumerate_fort_kad_splits(
            remainder=total_dur - km_dur_est, km_dur=km_dur_est, bl=bl,
        ))
    per_stratum: int = max(2, PHASE3_SUBJECT_CAP // max(n_strata, 1))

    for km in kopfmotiv_candidates:
        km_dur: Fraction = sum(km.durations, Fraction(0))
        remainder: Fraction = total_dur - km_dur
        assert remainder > Fraction(0), (
            f"KM duration {km_dur} exceeds total {total_dur}"
        )
        # Pitch levels from interval-based enumeration (no wrapping).
        km_pls: list[int] = list(km.pitch_levels)
        km_min_pl: int = min(km_pls)
        km_max_pl: int = max(km_pls)
        km_final_pl: int = km_pls[-1]
        # Enumerate fort + kad rhythm splits for this km's remainder.
        fort_kad_splits: list[tuple[Fraction, Fraction]] = _enumerate_fort_kad_splits(
            remainder=remainder,
            km_dur=km_dur,
            bl=bl,
        )
        rng.shuffle(fort_kad_splits)
        for fort_dur, kad_dur in fort_kad_splits:
            stratum_count: int = 0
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
                if stratum_count >= per_stratum:
                    break
                fort_strong, fort_weak = classify_beats(
                    durations=fort_rhythm,
                    zone_onset=fort_onset,
                    metre=brief.metre,
                )
                fort_ctx: SolverContext = SolverContext(
                    melodic=MelodicSpec(
                        mode=brief.mode,
                        metre=brief.metre,
                        harmonic_slots=harmonic_slots,
                        inversion_distances=brief.inversion_distances,
                        durations=fort_rhythm,
                        zone_onset=fort_onset,
                        strong_indices=fort_strong,
                        weak_indices=fort_weak,
                        kopfmotiv_intervals=km_intervals,
                        zone_tag="fortspinnung",
                        closing_degrees=None,
                        tonic_max_recurrence=TONIC_MAX_RECURRENCE,
                        max_leap_diatonic=max_leap_diatonic,
                        contour=brief.contour,
                        preceding_degree=km.degrees[-1],
                    ),
                    register=RegisterBounds(
                        max_span_diatonic=max_span_diatonic,
                        initial_pitch_level=km_final_pl,
                        global_pl_bounds=(km_min_pl, km_max_pl),
                        tessitura_pl_bounds=None,
                    ),
                    counterpoint=CounterpointSpec(fixed_voices=[]),
                    objective_weights=objective_weights,
                    counterpoint_weights=CounterpointWeights(),
                    time_limit_ms=SOLVER_TIME_LIMIT_MS,
                )
                fort_solution: tuple[list[int], list[int]] | None = solve_pitch_sequence(ctx=fort_ctx)
                if fort_solution is None:
                    n_fort_infeasible += 1
                    continue
                fort_result, fort_pls = fort_solution
                combined_min_pl: int = min(km_min_pl, min(fort_pls))
                combined_max_pl: int = max(km_max_pl, max(fort_pls))
                combined_final_pl: int = fort_pls[-1]
                # Try at most 2 kad rhythms per fort.
                kad_attempts: int = 0
                for kad_rhythm in kad_rhythms:
                    if kad_attempts >= 2:
                        break
                    kad_attempts += 1
                    kad_strong, kad_weak = classify_beats(
                        durations=kad_rhythm,
                        zone_onset=kad_onset,
                        metre=brief.metre,
                    )
                    kad_ctx: SolverContext = SolverContext(
                        melodic=MelodicSpec(
                            mode=brief.mode,
                            metre=brief.metre,
                            harmonic_slots=harmonic_slots,
                            inversion_distances=brief.inversion_distances,
                            durations=kad_rhythm,
                            zone_onset=kad_onset,
                            strong_indices=kad_strong,
                            weak_indices=kad_weak,
                            kopfmotiv_intervals=None,
                            zone_tag="kadenz",
                            closing_degrees=closing_degrees,
                            tonic_max_recurrence=99,
                            max_leap_diatonic=max_leap_diatonic,
                            contour="descending",
                            preceding_degree=fort_result[-1],
                        ),
                        register=RegisterBounds(
                            max_span_diatonic=max_span_diatonic,
                            initial_pitch_level=combined_final_pl,
                            global_pl_bounds=(combined_min_pl, combined_max_pl),
                            tessitura_pl_bounds=None,
                        ),
                        counterpoint=CounterpointSpec(fixed_voices=[]),
                        objective_weights=objective_weights,
                        counterpoint_weights=CounterpointWeights(),
                        time_limit_ms=SOLVER_TIME_LIMIT_MS,
                    )
                    kad_solution: tuple[list[int], list[int]] | None = solve_pitch_sequence(ctx=kad_ctx)
                    if kad_solution is None:
                        n_kad_infeasible += 1
                        continue
                    kad_result, kad_pls = kad_solution
                    deg_seq: tuple[int, ...] = (
                        tuple(km.degrees) + tuple(fort_result) + tuple(kad_result)
                    )
                    # Reject cross-zone oscillation: d[k] == d[k+2] anywhere
                    if any(d1 == d2 for d1, d2 in zip(deg_seq, deg_seq[2:])):
                        continue
                    if deg_seq in seen_degree_seqs:
                        continue
                    seen_degree_seqs.add(deg_seq)
                    n_yielded += 1
                    yield ContinuationCandidate(
                        km_degrees=km.degrees,
                        km_durations=km.durations,
                        km_stretto_offset=km.stretto_offset,
                        fort_degrees=fort_result,
                        kad_degrees=kad_result,
                        fort_rhythm=fort_rhythm,
                        kad_rhythm=kad_rhythm,
                        km_score=km.score,
                        pitch_levels=km_pls + fort_pls + kad_pls,
                        gesture=km.gesture,
                    )
                    stratum_count += 1

    _logger.debug(
        "Phase 3 complete: %d unique subjects, %d fort infeasible, %d kad infeasible",
        n_yielded, n_fort_infeasible, n_kad_infeasible,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------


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


def _extract_km_intervals(
    degrees: tuple[int, ...],
) -> tuple[int, ...]:
    """Extract the interval pattern from a Kopfmotiv degree sequence."""
    raw: list[int] = [d2 - d1 for d1, d2 in zip(degrees, degrees[1:])]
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
