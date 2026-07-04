"""Phase 3 helpers: build the SolverContext for a fort or kad zone candidate."""

from fractions import Fraction

from common.domain import ResolvedBrief
from theory.sg_constants import (
    SOLVER_TIME_LIMIT_MS,
    TONIC_MAX_RECURRENCE,
)
from theory.rhythm_enumerate import classify_beats
from subject_generator.solver import (
    CounterpointSpec,
    CounterpointWeights,
    MelodicSpec,
    ObjectiveWeights,
    RegisterBounds,
    SolverContext,
)

_KAD_TONIC_MAX_RECURRENCE: int = 99


def build_fort_context(
    fort_rhythm: list[Fraction],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    objective_weights: ObjectiveWeights,
    fort_onset: Fraction,
    km_intervals: tuple[int, ...],
    preceding_degree: int,
    max_leap_diatonic: int,
    max_span_diatonic: int,
    km_final_pl: int,
    km_min_pl: int,
    km_max_pl: int,
) -> SolverContext:
    """Assemble the fortspinnung-zone SolverContext for one rhythm candidate."""
    fort_strong, fort_weak = classify_beats(
        durations=fort_rhythm,
        zone_onset=fort_onset,
        metre=brief.metre,
    )
    return SolverContext(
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
            preceding_degree=preceding_degree,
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


def build_kad_context(
    kad_rhythm: list[Fraction],
    fort_result: list[int],
    combined_min_pl: int,
    combined_max_pl: int,
    combined_final_pl: int,
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    objective_weights: ObjectiveWeights,
    kad_onset: Fraction,
    closing_degrees: frozenset[int],
    max_leap_diatonic: int,
    max_span_diatonic: int,
) -> SolverContext:
    """Assemble the kadenz-zone SolverContext for one rhythm candidate."""
    kad_strong, kad_weak = classify_beats(
        durations=kad_rhythm,
        zone_onset=kad_onset,
        metre=brief.metre,
    )
    return SolverContext(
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
            tonic_max_recurrence=_KAD_TONIC_MAX_RECURRENCE,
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
