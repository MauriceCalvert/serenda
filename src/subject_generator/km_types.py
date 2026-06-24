"""Shared value types for the Kopfmotiv search/evaluation seam.

`KopfmotivCandidate` and `PairQualityScore` are the data shapes that the
*search* (`kopfmotiv`) produces and the *evaluation* (`objective`) defines and
scores.  Neither module owns them: promoting them here keeps a shape change in
one module from dragging the other through its churn (subject_generator
decomposition design, sec. 3.1).  Both modules import these types from here;
`objective` additionally re-exports them so external importers that already do
``from subject_generator.objective import KopfmotivCandidate`` keep resolving
unchanged.
"""

import dataclasses
from fractions import Fraction

__all__ = [
    "KopfmotivCandidate",
    "PairQualityScore",
]


@dataclasses.dataclass(frozen=True)
class PairQualityScore:
    """Multi-viewpoint quality assessment of a subject+CS pair."""
    solo_melody_subject: float
    solo_melody_cs: float
    pair_consonance: float
    invertibility_clean: bool
    stretto_clean_offsets: int
    sequenceable_levels: int
    fragment_yield: int
    total: float
    hard_violations: int


@dataclasses.dataclass(frozen=True)
class KopfmotivCandidate:
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    pitch_levels: tuple[int, ...]
    stretto_offset: Fraction
    score: float
    n_clean_stretto_offsets: int
    n_clean_inversion_keys: int
    n_transposable_levels: int
    fragmentation_score: int
    melodic_score: float
    # Phase S S1: the head gesture this candidate was instantiated
    # from; None for the v8 brute enumeration. Rides through the
    # continuation into the pair for the trace and the subjects tab.
    gesture: str | None = None
