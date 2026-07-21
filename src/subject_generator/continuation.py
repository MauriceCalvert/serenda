"""Phase 3: Continuation search -- fort/kad enumeration and diversity selection."""

import logging
import random
from collections.abc import Iterator
from fractions import Fraction

from common.domain import ContinuationCandidate, ResolvedBrief
from theory.metre import bar_length
from subject_generator.objective import KopfmotivCandidate
from subject_generator.solver import ObjectiveWeights
from subject_generator.continuation_split_solve import _compute_per_stratum
from subject_generator.continuation_replay import (
    STAT_FORT_INFEASIBLE,
    STAT_KAD_INFEASIBLE,
    STAT_YIELDED,
    _search_km,
)
from subject_generator.continuation_rhythm_splits import _semitones_to_diatonic_leap

__all__ = ["search_continuations"]


_logger: logging.Logger = logging.getLogger(__name__)

_N_STATS: int = 3

# Progress heartbeat for LARGE kopfmotiv pools (the exhaustive keep_all sweep,
# subject_dcp_search): one INFO line every this-many heads. A production pool is
# the rhythm-deduped, MIN_POOL-backfilled selection (kopfmotiv_min_pool = 20),
# at or below this stride, so its log output is unchanged.
_PROGRESS_STRIDE_KMS: int = 20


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
    stats: list[int] = [0] * _N_STATS

    # Budget: distribute solver calls evenly across (km, split) strata.
    per_stratum: int = _compute_per_stratum(
        kopfmotiv_candidates=kopfmotiv_candidates,
        total_dur=total_dur,
        metre=brief.metre,
    )

    for km_idx, km in enumerate(kopfmotiv_candidates):
        if km_idx > 0 and km_idx % _PROGRESS_STRIDE_KMS == 0:
            _logger.info(
                "Phase 3 progress: head %d/%d, %d unique subjects yielded",
                km_idx, len(kopfmotiv_candidates), stats[STAT_YIELDED],
            )
        yield from _search_km(
            km=km,
            brief=brief,
            harmonic_slots=harmonic_slots,
            rng=rng,
            objective_weights=objective_weights,
            closing_degrees=closing_degrees,
            max_leap_diatonic=max_leap_diatonic,
            max_span_diatonic=max_span_diatonic,
            total_dur=total_dur,
            bl=bl,
            per_stratum=per_stratum,
            seen_degree_seqs=seen_degree_seqs,
            stats=stats,
        )

    _logger.debug(
        "Phase 3 complete: %d unique subjects, %d fort infeasible, %d kad infeasible",
        stats[STAT_YIELDED], stats[STAT_FORT_INFEASIBLE], stats[STAT_KAD_INFEASIBLE],
    )
