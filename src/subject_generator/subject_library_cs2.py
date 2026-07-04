"""Validation of the optional second countersubject (cs2) of a SubjectPair.

The four cs2 fields must be present together or absent together; when present
they must satisfy the same degree, duration, and skeleton-consonance
invariants as the primary countersubject.
"""
from fractions import Fraction

from common.domain import SubjectPair

from subject_generator.subject_library_consonance import (
    DEGREE_MAX,
    DEGREE_MIN,
    VALID_INVERSION_INTERVALS,
    consonance_set,
)


def _check_cs2(pair: SubjectPair, subj_total: Fraction) -> None:
    """Checks 14-15: cs2 fields present-together and internally consistent."""
    # 14. cs2 fields all None or all non-None
    cs2_fields = [
        pair.cs2_degrees,
        pair.cs2_durations,
        pair.cs2_inversion_interval,
        pair.cs2_skeleton,
    ]
    cs2_none_count: int = sum(1 for f in cs2_fields if f is None)
    if cs2_none_count not in (0, len(cs2_fields)):
        raise ValueError(
            f"cs2 fields must be all None or all non-None; "
            f"{cs2_none_count} of {len(cs2_fields)} are None"
        )

    # 15. cs2 validation when present
    if pair.cs2_degrees is not None:
        assert pair.cs2_durations is not None
        assert pair.cs2_inversion_interval is not None
        assert pair.cs2_skeleton is not None

        if pair.cs2_inversion_interval not in VALID_INVERSION_INTERVALS:
            raise ValueError(
                f"cs2_inversion_interval must be in "
                f"{sorted(VALID_INVERSION_INTERVALS)}; "
                f"got {pair.cs2_inversion_interval}"
            )
        if len(pair.cs2_degrees) != len(pair.cs2_durations):
            raise ValueError(
                f"cs2_degrees length ({len(pair.cs2_degrees)}) != "
                f"cs2_durations length ({len(pair.cs2_durations)})"
            )
        for i, d in enumerate(pair.cs2_degrees):
            if not (DEGREE_MIN <= d <= DEGREE_MAX):
                raise ValueError(
                    f"cs2_degrees[{i}] = {d} out of range "
                    f"[{DEGREE_MIN}, {DEGREE_MAX}]"
                )
        cs2_total: Fraction = sum(pair.cs2_durations, Fraction(0))
        if cs2_total != subj_total:
            raise ValueError(
                f"cs2 durations sum ({cs2_total}) != "
                f"subject durations sum ({subj_total})"
            )
        cs2_cset: frozenset[int] = consonance_set(
            inversion_interval=pair.cs2_inversion_interval,
        )
        for idx, (beat_offset, vertical) in enumerate(pair.cs2_skeleton):
            if vertical % 7 not in cs2_cset:
                raise ValueError(
                    f"cs2_skeleton[{idx}] vertical {vertical} (mod 7 = "
                    f"{vertical % 7}) not in "
                    f"consonance_set({pair.cs2_inversion_interval}) = {cs2_cset}"
                )
            flipped_cs2: int = (pair.cs2_inversion_interval - vertical) % 7
            if flipped_cs2 not in cs2_cset:
                raise ValueError(
                    f"cs2_skeleton[{idx}] inverted vertical "
                    f"({pair.cs2_inversion_interval} - {vertical}) % 7 = "
                    f"{flipped_cs2} not in "
                    f"consonance_set({pair.cs2_inversion_interval}) = {cs2_cset}"
                )
