"""Generate the tonal or real answer for a subject."""
from fractions import Fraction

__all__ = ["generate_answer"]


TONAL_TRANSPOSITION_TONIC_REGION:    int = 4  # diatonic steps up (fifth)
TONAL_TRANSPOSITION_DOMINANT_REGION: int = 3  # diatonic steps up (fourth)

TONIC_REGION:    frozenset[int] = frozenset({1, 2, 3, 4})
DOMINANT_REGION: frozenset[int] = frozenset({5, 6, 7})

VALID_ANSWER_TYPES:    frozenset[str] = frozenset({"tonal", "real", "octave"})
VALID_OPENING_DEGREES: frozenset[int] = frozenset({1, 5})


def generate_answer(
    subject_degrees:   list[int],
    subject_durations: list[Fraction],
    answer_type:       str,
    opening_degree:    int,
    subject_modulates: bool,
    answer_key_path:   list[str] | None,
    home_key:          str,
) -> tuple[list[int], list[Fraction]]:
    """Generate the tonal or real answer for a subject."""
    if len(subject_degrees) != len(subject_durations):
        raise ValueError(
            f"subject_degrees length ({len(subject_degrees)}) must equal "
            f"subject_durations length ({len(subject_durations)}). "
            f"Fix the caller to pass matching lists."
        )
    for i, deg in enumerate(subject_degrees):
        if deg < 1 or deg > 7:
            raise ValueError(
                f"subject_degrees[{i}] = {deg} is out of range [1, 7]. "
                f"All degrees must be diatonic scale degrees 1-7."
            )
    if answer_type not in VALID_ANSWER_TYPES:
        raise ValueError(
            f"answer_type {answer_type!r} is not valid. "
            f"Must be one of {sorted(VALID_ANSWER_TYPES)}."
        )
    if opening_degree not in VALID_OPENING_DEGREES:
        raise ValueError(
            f"opening_degree {opening_degree!r} is not valid. "
            f"Must be one of {sorted(VALID_OPENING_DEGREES)}."
        )
    if subject_modulates and (answer_key_path is None or len(answer_key_path) == 0):
        raise ValueError(
            f"subject_modulates=True requires a non-empty answer_key_path. "
            f"Provide the key path for the modulating answer."
        )
    if not subject_modulates and answer_key_path is not None:
        raise ValueError(
            f"subject_modulates=False but answer_key_path={answer_key_path!r} was supplied. "
            f"Set answer_key_path=None when the subject does not modulate."
        )

    if answer_type == "octave":
        return list(subject_degrees), list(subject_durations)

    answer_degrees: list[int]

    if answer_type == "real":
        answer_degrees = [
            ((deg - 1 + 4) % 7) + 1
            for deg in subject_degrees
        ]
    else:
        answer_degrees = _tonal_answer_degrees(
            subject_degrees=subject_degrees,
            opening_degree=opening_degree,
        )

    for i, deg in enumerate(answer_degrees):
        if deg < 1 or deg > 7:
            raise ValueError(
                f"answer_degrees[{i}] = {deg} is out of range [1, 7] after transposition. "
                f"This indicates a bug in the wrapping formula."
            )

    return (answer_degrees, list(subject_durations))


def _tonal_answer_degrees(
    subject_degrees: list[int],
    opening_degree:  int,
) -> list[int]:
    """Return tonal-answer degrees: mutate transposition at the tonic-dominant boundary."""
    mut_idx: int = _find_mutation_point(
        degrees=subject_degrees,
        opening_degree=opening_degree,
    )
    other_transposition: int = (
        TONAL_TRANSPOSITION_DOMINANT_REGION
        if opening_degree == 1
        else TONAL_TRANSPOSITION_TONIC_REGION
    )
    answer_degrees: list[int] = []
    for i, deg in enumerate(subject_degrees):
        if i < mut_idx:
            transposition: int = _transposition_for(
                degree=deg,
                opening_degree=opening_degree,
            )
        else:
            transposition = other_transposition
        answer_degrees.append(((deg - 1 + transposition) % 7) + 1)
    return answer_degrees


def _find_mutation_point(
    degrees:        list[int],
    opening_degree: int,
) -> int:
    """Return index of the first degree that crosses the tonic-dominant boundary."""
    if opening_degree == 1:
        opening_region: frozenset[int] = TONIC_REGION
        other_region:   frozenset[int] = DOMINANT_REGION
    else:
        opening_region = DOMINANT_REGION
        other_region   = TONIC_REGION

    for i, deg in enumerate(degrees):
        if deg in other_region:
            return i
    return len(degrees)


def _region(degree: int, opening_degree: int) -> str:
    """Return 'opening' or 'other' based on which region the degree belongs to."""
    if opening_degree == 1:
        return "opening" if degree in TONIC_REGION else "other"
    return "opening" if degree in DOMINANT_REGION else "other"


def _transposition_for(degree: int, opening_degree: int) -> int:
    """Return the diatonic transposition for this degree given opening_degree."""
    region: str = _region(degree=degree, opening_degree=opening_degree)
    if region == "opening":
        return (
            TONAL_TRANSPOSITION_TONIC_REGION
            if opening_degree == 1
            else TONAL_TRANSPOSITION_DOMINANT_REGION
        )
    return (
        TONAL_TRANSPOSITION_DOMINANT_REGION
        if opening_degree == 1
        else TONAL_TRANSPOSITION_TONIC_REGION
    )
