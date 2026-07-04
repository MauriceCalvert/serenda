"""Kopfmotiv scoring, ranking, and pair quality assessment.

Facade: the implementation is split across sibling modules for M008
(module-size). This module re-exports the stable public surface so external
callers keep resolving ``from subject_generator.objective import <name>``
unchanged.

- ``objective_transform_counts`` -- clean stretto/inversion/sequence counts and
  the fragmentation score (plus ``CANONICAL_KEYS``).
- ``objective_kopfmotiv_score`` -- ``score_kopfmotiv`` and its melodic-quality
  scoring.
- ``objective_pair_quality`` -- ``score_pair_quality`` and solo-melody scoring.
- ``objective_pair_consonance`` -- the strong-beat consonance scan it uses.
- ``objective_ranking`` -- ``rank_candidates``.
"""

from subject_generator.km_types import KopfmotivCandidate, PairQualityScore
from subject_generator.objective_transform_counts import (
    compute_fragmentation_score,
    count_clean_inversion_keys,
    count_clean_stretto_offsets,
    count_transposable_levels,
)
from subject_generator.objective_kopfmotiv_score import score_kopfmotiv
from subject_generator.objective_pair_quality import score_pair_quality
from subject_generator.objective_ranking import rank_candidates

__all__ = [
    "KopfmotivCandidate",
    "PairQualityScore",
    "compute_fragmentation_score",
    "count_clean_inversion_keys",
    "count_clean_stretto_offsets",
    "count_transposable_levels",
    "rank_candidates",
    "score_kopfmotiv",
    "score_pair_quality",
]


# `KopfmotivCandidate` and `PairQualityScore` are defined in `km_types` (the
# shared value-types module) and imported above; they are listed in `__all__`
# so external importers that do
# `from subject_generator.objective import KopfmotivCandidate` keep resolving
# unchanged (neither module owns the shape).
