"""Phase 3 helpers: per-stratum budget and the rng-free parallel solve of one split."""

from fractions import Fraction

from common.domain import ResolvedBrief
from theory.sg_constants import PHASE3_SUBJECT_CAP
from theory.metre import bar_length
from subject_generator.objective import KopfmotivCandidate
from subject_generator.solve_pool import solve_batch
from subject_generator.solver import ObjectiveWeights, SolverContext
from subject_generator.continuation_rhythm_splits import _enumerate_fort_kad_splits
from subject_generator.continuation_solver_context import (
    build_fort_context,
    build_kad_context,
)

_MAX_KAD_ATTEMPTS: int = 2

_Solution = tuple[list[int], list[int]] | None


def _compute_per_stratum(
    kopfmotiv_candidates: list[KopfmotivCandidate],
    total_dur: Fraction,
    metre: str,
) -> int:
    """Distribute the Phase-3 subject budget evenly across (km, split) strata."""
    bl: Fraction = bar_length(metre=metre)
    n_strata: int = 0
    for km in kopfmotiv_candidates:
        km_dur_est: Fraction = sum(km.durations, Fraction(0))
        n_strata += len(_enumerate_fort_kad_splits(
            remainder=total_dur - km_dur_est, km_dur=km_dur_est, bl=bl,
        ))
    return max(2, PHASE3_SUBJECT_CAP // max(n_strata, 1))


def _solve_split(
    fort_rhythms: list[list[Fraction]],
    kad_rhythms: list[list[Fraction]],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    objective_weights: ObjectiveWeights,
    closing_degrees: frozenset[int],
    fort_onset: Fraction,
    kad_onset: Fraction,
    km_intervals: tuple[int, ...],
    preceding_degree: int,
    max_leap_diatonic: int,
    max_span_diatonic: int,
    km_final_pl: int,
    km_min_pl: int,
    km_max_pl: int,
) -> tuple[list[_Solution], list[_Solution], dict[tuple[int, int], int]]:
    """Solve every fort candidate, then the first two kad per feasible fort.

    Touches NO rng: byte-identical to the old serial fort/kad nest because every
    solve is deterministic-time-bounded (#0020). Returns the fort solutions, the
    flattened kad solutions, and the (fort index, kad index) -> kad-slot index map.
    """
    fort_solutions: list[_Solution] = solve_batch([
        build_fort_context(
            fort_rhythm=fr,
            brief=brief,
            harmonic_slots=harmonic_slots,
            objective_weights=objective_weights,
            fort_onset=fort_onset,
            km_intervals=km_intervals,
            preceding_degree=preceding_degree,
            max_leap_diatonic=max_leap_diatonic,
            max_span_diatonic=max_span_diatonic,
            km_final_pl=km_final_pl,
            km_min_pl=km_min_pl,
            km_max_pl=km_max_pl,
        )
        for fr in fort_rhythms
    ])
    # The first two kad candidates per feasible fort (the serial loop tried at
    # most two), flattened for one parallel solve and indexed back by (fi, ki).
    n_kad_try: int = min(_MAX_KAD_ATTEMPTS, len(kad_rhythms))
    kad_ctxs: list[SolverContext] = []
    kad_pos: dict[tuple[int, int], int] = {}
    for fi, fsol in enumerate(fort_solutions):
        if fsol is None:
            continue
        f_result, f_pls = fsol
        c_min: int = min(km_min_pl, min(f_pls))
        c_max: int = max(km_max_pl, max(f_pls))
        c_final: int = f_pls[-1]
        for ki in range(n_kad_try):
            kad_pos[(fi, ki)] = len(kad_ctxs)
            kad_ctxs.append(build_kad_context(
                kad_rhythm=kad_rhythms[ki],
                fort_result=f_result,
                combined_min_pl=c_min,
                combined_max_pl=c_max,
                combined_final_pl=c_final,
                brief=brief,
                harmonic_slots=harmonic_slots,
                objective_weights=objective_weights,
                kad_onset=kad_onset,
                closing_degrees=closing_degrees,
                max_leap_diatonic=max_leap_diatonic,
                max_span_diatonic=max_span_diatonic,
            ))
    kad_solutions: list[_Solution] = solve_batch(kad_ctxs)
    return fort_solutions, kad_solutions, kad_pos
