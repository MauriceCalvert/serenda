"""Consonance-clash repair for CS kopfmotiv candidates (strong-beat adjustment)."""

from fractions import Fraction

from theory.sg_constants import PITCH_ADJUSTMENT_MAX_FRACTION
from theory.harmony import (
    degree_distance,
    wrap_degree,
)
from theory.metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)

from subject_generator.transform_result import TransformResult


def _adjust_for_consonance(
    result: TransformResult,
    subject_degrees: list[int],
    subject_onsets: list[Fraction],
    safe_set: frozenset[int],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> TransformResult | None:
    """Adjust up to 1/3 of pitches by 1 step to fix consonance clashes."""
    cs_onsets: list[Fraction] = build_onset_list(durations=list(result.durations))
    degrees: list[int] = list(result.degrees)
    n: int = len(degrees)
    max_adjustments: int = max(1, int(n * PITCH_ADJUSTMENT_MAX_FRACTION))
    adjustments: int = 0
    for i in range(n):
        onset: Fraction = cs_onsets[i] + zone_onset
        if not is_strong_beat_onset(onset=onset, metre=metre):
            continue
        subj_deg: int = degree_sounding_at(
            position=onset,
            onsets=subject_onsets,
            degrees=subject_degrees,
        )
        interval: int = (subj_deg - degrees[i]) % 7
        if interval in safe_set:
            continue
        # Attempt single-step adjustment preserving contour
        new_value: int | None = _find_step_adjustment(
            degrees=degrees,
            index=i,
            subj_deg=subj_deg,
            safe_set=safe_set,
        )
        if new_value is None:
            return None
        degrees[i] = new_value
        adjustments += 1
        if adjustments > max_adjustments:
            return None
    suffix: str = "_adjusted" if adjustments > 0 else ""
    return TransformResult(
        degrees=tuple(degrees),
        durations=result.durations,
        transform_name=result.transform_name + suffix,
        source=result.source,
    )


def _find_step_adjustment(
    degrees: list[int],
    index: int,
    subj_deg: int,
    safe_set: frozenset[int],
) -> int | None:
    """Return a contour-preserving single-step degree that lands in safe_set, else None."""
    for delta in (1, -1):
        candidate: int = wrap_degree(d=degrees[index] + delta)
        new_interval: int = (subj_deg - candidate) % 7
        if new_interval not in safe_set:
            continue
        if _preserves_contour(
            degrees=degrees,
            index=index,
            new_value=candidate,
        ):
            return candidate
    return None


def _preserves_contour(
    degrees: list[int],
    index: int,
    new_value: int,
) -> bool:
    """Check that replacing degrees[index] preserves interval direction signs."""
    if index > 0:
        orig_dir: int = degree_distance(d1=degrees[index - 1], d2=degrees[index])
        new_dir: int = degree_distance(d1=degrees[index - 1], d2=new_value)
        if orig_dir > 0 and new_dir <= 0:
            return False
        if orig_dir < 0 and new_dir >= 0:
            return False
    if index < len(degrees) - 1:
        orig_dir_fwd: int = degree_distance(d1=degrees[index], d2=degrees[index + 1])
        new_dir_fwd: int = degree_distance(d1=new_value, d2=degrees[index + 1])
        if orig_dir_fwd > 0 and new_dir_fwd <= 0:
            return False
        if orig_dir_fwd < 0 and new_dir_fwd >= 0:
            return False
    return True
