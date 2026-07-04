"""Candidate ranking by per-genre weighted score.

Split out of ``objective`` (M008 module-size). ``rank_candidates`` sorts scored
Kopfmotiv candidates by their (already genre-weighted) score, breaking ties with
the genre profile's four integer-count tie-break axes.
"""

from subject_generator.km_types import KopfmotivCandidate
from subject_generator.kopfmotiv_viewpoints import (
    profile_for_genre,
)


def rank_candidates(
    candidates: list[KopfmotivCandidate],
    genre_type: str,
) -> list[KopfmotivCandidate]:
    """Sort candidates by per-genre weighted score (descending).

    The genre_type is used during score_kopfmotiv to compute the weighted
    total, so by the time candidates reach this function their .score
    already reflects genre-specific priorities.  Sort by score, then break
    ties by the genre's four integer-count tie-break axes.

    The tie-break order is NOT restated here: it is derived from the
    viewpoint registry's per-genre profile, which declares exactly the four
    `tie_break` viewpoints in the genre-permuted order and resolves each to
    its bound `KopfmotivCandidate` field (the `sequence` -> `n_transposable_levels`
    rename is bound there, and the weighted-only `melodic` axis is excluded
    from the key there).
    """
    profile = profile_for_genre(genre_type=genre_type)
    fields: tuple[str, ...] = profile.tie_break_fields()
    return sorted(
        candidates,
        key=lambda c: (c.score, *(getattr(c, f) for f in fields)),
        reverse=True,
    )
