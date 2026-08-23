# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The tonal / real / octave answer transform (design S5/S8).

COPIED and adapted from subject_generator.answer_generator (operator ruling: no import
from the doomed SG). Operates purely on 1-based scale degrees; durations pass through.
The real answer transposes every degree up a diatonic fifth; the tonal answer switches to
the complementary interval once the line crosses the tonic<->dominant boundary.
"""

from fractions import Fraction

_TONIC_STEP: int = 4       # a diatonic fifth up
_DOMINANT_STEP: int = 3    # a diatonic fourth up
_TONIC_REGION: frozenset[int] = frozenset({1, 2, 3, 4})
_DOMINANT_REGION: frozenset[int] = frozenset({5, 6, 7})
ANSWER_TYPES: frozenset[str] = frozenset({"tonal", "real", "octave"})
# The opening gesture is the first two notes: a dominant note reached later, in the
# body of the subject, does NOT call for a tonal answer (mirror of the SG's
# subject_dcp_answer._HEAD_LEN).
_HEAD_LEN: int = 2


def derive_answer_type(subject_degrees: list[int], opening_degree: int) -> str:
    """The answer a subject calls for: "tonal" when its HEAD emphasises the dominant --
    it opens on the dominant, or reaches the dominant region {5,6,7} within its first
    two notes (the classical tonic<->dominant opening gesture) -- else "real".

    Mirrors subject_generator.subject_dcp_answer._head_emphasises_dominant, recopied
    here (like generate_answer itself) so counterpoint never imports the doomed SG."""
    assert opening_degree in (1, 5), f"opening_degree {opening_degree} must be 1 or 5"
    if opening_degree == 5:
        return "tonal"
    return "tonal" if any(d in _DOMINANT_REGION for d in subject_degrees[:_HEAD_LEN]) else "real"


def generate_answer(
    subject_degrees: list[int], subject_durations: list[Fraction],
    answer_type: str, opening_degree: int,
) -> tuple[list[int], list[Fraction]]:
    """(answer_degrees, answer_durations) for a subject. Durations are unchanged."""
    assert answer_type in ANSWER_TYPES, f"answer_type {answer_type!r} not in {sorted(ANSWER_TYPES)}"
    assert opening_degree in (1, 5), f"opening_degree {opening_degree} must be 1 or 5"
    assert len(subject_degrees) == len(subject_durations), "degree/duration length mismatch"
    if answer_type == "octave":
        return list(subject_degrees), list(subject_durations)
    if answer_type == "real":
        degrees = [((deg - 1 + _TONIC_STEP) % 7) + 1 for deg in subject_degrees]
    else:
        degrees = _tonal_answer(subject_degrees=subject_degrees, opening_degree=opening_degree)
    assert all(1 <= d <= 7 for d in degrees), "answer degree out of [1,7] -- wrapping bug"
    return degrees, list(subject_durations)


def _tonal_answer(subject_degrees: list[int], opening_degree: int) -> list[int]:
    mut_idx: int = _mutation_point(degrees=subject_degrees, opening_degree=opening_degree)
    other: int = _DOMINANT_STEP if opening_degree == 1 else _TONIC_STEP
    out: list[int] = []
    for i, deg in enumerate(subject_degrees):
        step: int = _step_for(degree=deg, opening_degree=opening_degree) if i < mut_idx else other
        out.append(((deg - 1 + step) % 7) + 1)
    return out


def _mutation_point(degrees: list[int], opening_degree: int) -> int:
    other_region = _DOMINANT_REGION if opening_degree == 1 else _TONIC_REGION
    for i, deg in enumerate(degrees):
        if deg in other_region:
            return i
    return len(degrees)


def _step_for(degree: int, opening_degree: int) -> int:
    opening_region = _TONIC_REGION if opening_degree == 1 else _DOMINANT_REGION
    in_opening: bool = degree in opening_region
    if opening_degree == 1:
        return _TONIC_STEP if in_opening else _DOMINANT_STEP
    return _DOMINANT_STEP if in_opening else _TONIC_STEP
