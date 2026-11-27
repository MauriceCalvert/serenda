"""Functional minor inflections for isolated subject and audition lines."""
from collections.abc import Iterable, Sequence

from theory.leading_tone import LEADING_TONE_DEGREE, RAISED, SUBMEDIANT_DEGREE

_DOMINANT_PARTNERS: frozenset[int] = frozenset({2, 5})


def minor_inflections_legal(
    degrees: Sequence[int], pitches: Sequence[int], alterations: Sequence[int],
    *, dominant_support: frozenset[int] = frozenset(), indices: Iterable[int] | None = None,
) -> bool:
    """A raised sixth ascends into the raised seventh; a raised seventh needs V or i."""
    for i in range(len(degrees)) if indices is None else indices:
        degree = degrees[i]
        if alterations[i] != RAISED:
            continue
        motion = pitches[i + 1] - pitches[i] if i + 1 < len(pitches) else None
        if degree == SUBMEDIANT_DEGREE and (
                motion != 2 or degrees[i + 1] != LEADING_TONE_DEGREE or alterations[i + 1] != RAISED):
            return False
        if degree != LEADING_TONE_DEGREE:
            continue
        neighbours = degrees[max(i - 1, 0):i] + degrees[i + 1:i + 2]
        if not (motion == 1 and degrees[i + 1] == 1) and i not in dominant_support and not _DOMINANT_PARTNERS.intersection(neighbours):
            return False
    return True
