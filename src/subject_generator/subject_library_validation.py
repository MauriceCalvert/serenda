"""Validation of a SubjectPair against the subject-library invariants.

``validate_pair`` orchestrates a sequence of independent checks, each in its
own helper. Every helper raises ``ValueError`` on the first failure, matching
the original single-function behaviour exactly.
"""
from fractions import Fraction

from common.domain import SubjectPair

from subject_generator.subject_library_consonance import (
    DEGREE_MAX,
    DEGREE_MIN,
    VALID_ANSWER_TYPES,
    VALID_INVERSION_INTERVALS,
    consonance_set,
)
from subject_generator.subject_library_cs2 import _check_cs2


def _check_scalar_fields(pair: SubjectPair) -> None:
    """Checks 1-2: inversion_interval and answer_type membership."""
    # 1. inversion_interval
    if pair.inversion_interval not in VALID_INVERSION_INTERVALS:
        raise ValueError(
            f"inversion_interval must be in {sorted(VALID_INVERSION_INTERVALS)}; "
            f"got {pair.inversion_interval}"
        )

    # 2. answer_type
    if pair.answer_type not in VALID_ANSWER_TYPES:
        raise ValueError(
            f"answer_type must be one of {sorted(VALID_ANSWER_TYPES)}; "
            f"got {pair.answer_type!r}"
        )


def _check_lengths(pair: SubjectPair) -> None:
    """Checks 3-4: subject and cs degree/duration lengths match."""
    # 3. subject lengths match
    if len(pair.subject_degrees) != len(pair.subject_durations):
        raise ValueError(
            f"subject_degrees length ({len(pair.subject_degrees)}) != "
            f"subject_durations length ({len(pair.subject_durations)})"
        )

    # 4. cs lengths match
    if len(pair.cs_degrees) != len(pair.cs_durations):
        raise ValueError(
            f"cs_degrees length ({len(pair.cs_degrees)}) != "
            f"cs_durations length ({len(pair.cs_durations)})"
        )


def _check_degree_ranges(pair: SubjectPair) -> None:
    """Check 5: subject and cs degrees in range."""
    # 5. degrees in range
    for i, d in enumerate(pair.subject_degrees):
        if not (DEGREE_MIN <= d <= DEGREE_MAX):
            raise ValueError(
                f"subject_degrees[{i}] = {d} out of range [{DEGREE_MIN}, {DEGREE_MAX}]"
            )
    for i, d in enumerate(pair.cs_degrees):
        if not (DEGREE_MIN <= d <= DEGREE_MAX):
            raise ValueError(
                f"cs_degrees[{i}] = {d} out of range [{DEGREE_MIN}, {DEGREE_MAX}]"
            )


def _check_durations(pair: SubjectPair) -> tuple[Fraction, int]:
    """Checks 6-7: durations sum to whole bars and cs matches subject.

    Returns the subject duration total and the integer bar count.
    """
    # 6. subject durations sum to whole bars
    subj_total: Fraction = sum(pair.subject_durations, Fraction(0))
    bar_count_frac: Fraction = subj_total / pair.bar_length
    if bar_count_frac != int(bar_count_frac):
        raise ValueError(
            f"subject durations sum ({subj_total}) is not a multiple of "
            f"bar_length ({pair.bar_length})"
        )

    # 7. cs durations sum equals subject durations sum
    cs_total: Fraction = sum(pair.cs_durations, Fraction(0))
    if cs_total != subj_total:
        raise ValueError(
            f"cs durations sum ({cs_total}) != subject durations sum ({subj_total})"
        )
    return subj_total, int(bar_count_frac)


def _check_skeleton(pair: SubjectPair, cset: frozenset[int]) -> None:
    """Checks 8-9: skeleton verticals and their inversions are consonant."""
    # 8. skeleton consonance
    for idx, (beat_offset, vertical) in enumerate(pair.skeleton):
        if vertical % 7 not in cset:
            raise ValueError(
                f"skeleton[{idx}] vertical {vertical} (mod 7 = {vertical % 7}) "
                f"not in consonance_set({pair.inversion_interval}) = {cset}"
            )

    # 9. skeleton inversion consonance
    for idx, (beat_offset, vertical) in enumerate(pair.skeleton):
        flipped: int = (pair.inversion_interval - vertical) % 7
        if flipped not in cset:
            raise ValueError(
                f"skeleton[{idx}] inverted vertical "
                f"({pair.inversion_interval} - {vertical}) % 7 = {flipped} "
                f"not in consonance_set({pair.inversion_interval}) = {cset}"
            )


def _check_annotation_and_mutations(pair: SubjectPair, bar_count: int) -> None:
    """Checks 10-11: harmonic_annotation length and tonal-answer indices."""
    # 10. harmonic_annotation length
    if len(pair.harmonic_annotation) != bar_count:
        raise ValueError(
            f"harmonic_annotation has {len(pair.harmonic_annotation)} entries; "
            f"expected {bar_count} (one per bar)"
        )

    # 11. tonal_answer_mutations indices in bounds
    for idx, (note_idx, delta) in enumerate(pair.tonal_answer_mutations):
        if not (0 <= note_idx < len(pair.subject_degrees)):
            raise ValueError(
                f"tonal_answer_mutations[{idx}] note_index {note_idx} "
                f"out of bounds [0, {len(pair.subject_degrees)})"
            )


def _check_stretto(pair: SubjectPair, subj_total: Fraction) -> None:
    """Checks 12-13: stretto quality and beat-offset bounds."""
    # 12. stretto_offsets quality in [0.0, 1.0]
    for idx, (offset, quality) in enumerate(pair.stretto_offsets):
        if not (0.0 <= quality <= 1.0):
            raise ValueError(
                f"stretto_offsets[{idx}] quality {quality} not in [0.0, 1.0]"
            )

    # 13. stretto_offsets beat offset > 0 and < total subject duration
    for idx, (offset, quality) in enumerate(pair.stretto_offsets):
        if offset <= Fraction(0):
            raise ValueError(
                f"stretto_offsets[{idx}] offset {offset} must be > 0"
            )
        if offset >= subj_total:
            raise ValueError(
                f"stretto_offsets[{idx}] offset {offset} must be < "
                f"total subject duration ({subj_total})"
            )


def validate_pair(pair: SubjectPair) -> None:
    """Validate a SubjectPair, raising ValueError on first failure."""
    _check_scalar_fields(pair=pair)
    _check_lengths(pair=pair)
    _check_degree_ranges(pair=pair)
    subj_total, bar_count = _check_durations(pair=pair)
    cset: frozenset[int] = consonance_set(
        inversion_interval=pair.inversion_interval,
    )
    _check_skeleton(pair=pair, cset=cset)
    _check_annotation_and_mutations(pair=pair, bar_count=bar_count)
    _check_stretto(pair=pair, subj_total=subj_total)
    _check_cs2(pair=pair, subj_total=subj_total)
