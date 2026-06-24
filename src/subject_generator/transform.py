"""Transformation catalogue for CS derivation from subject material."""

import dataclasses
from fractions import Fraction

from subject_generator.sg_constants import (
    CS_MIN_NOTE_DURATION,
    PITCH_ADJUSTMENT_MAX_FRACTION,
    TRANSFORM_SAFETY_ORDER,
    VALID_DURATIONS,
)
from subject_generator.harmony import (
    combined_safe_intervals,
    degree_distance,
    wrap_degree,
)
from subject_generator.metre import (
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)

__all__ = [
    "TransformResult",
    "apply_compound_transform",
    "apply_transform",
    "check_metric_accent",
    "generate_cs_kopfmotiv_candidates",
]


# ---------------------------------------------------------------------------
# Dataclass
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class TransformResult:
    """Result of applying a transformation to a degree/duration sequence."""
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    transform_name: str
    source: str


# ---------------------------------------------------------------------------
# Public API (alphabetical)
# ---------------------------------------------------------------------------


def apply_compound_transform(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    transforms: list[str],
    pivot_degree: int = 1,
) -> TransformResult | None:
    """Apply transforms in sequence; return None if any step fails."""
    assert len(transforms) > 0, "transforms list must not be empty"
    cur_deg: tuple[int, ...] = degrees
    cur_dur: tuple[Fraction, ...] = durations
    for t in transforms:
        result: TransformResult | None = apply_transform(
            degrees=cur_deg,
            durations=cur_dur,
            transform=t,
            pivot_degree=pivot_degree,
        )
        if result is None:
            return None
        cur_deg = result.degrees
        cur_dur = result.durations
    compound_name: str = "_".join(transforms)
    return TransformResult(
        degrees=cur_deg,
        durations=cur_dur,
        transform_name=compound_name,
        source="compound",
    )


def apply_transform(
    degrees: tuple[int, ...],
    durations: tuple[Fraction, ...],
    transform: str,
    pivot_degree: int = 1,
) -> TransformResult | None:
    """Apply a named transformation. Return None if a duration is invalid."""
    assert len(degrees) == len(durations), (
        f"degrees length {len(degrees)} != durations length {len(durations)}"
    )
    assert len(degrees) > 0, "Empty degree sequence"
    if transform == "inversion":
        new_degrees: tuple[int, ...] = tuple(
            _invert_degree(d=d, pivot=pivot_degree) for d in degrees
        )
        return TransformResult(
            degrees=new_degrees,
            durations=durations,
            transform_name="inversion",
            source="",
        )
    if transform == "augmentation":
        new_durations: list[Fraction] = []
        for dur in durations:
            doubled: Fraction = dur * 2
            if doubled not in VALID_DURATIONS:
                return None
            new_durations.append(doubled)
        return TransformResult(
            degrees=degrees,
            durations=tuple(new_durations),
            transform_name="augmentation",
            source="",
        )
    if transform == "diminution":
        new_durations_dim: list[Fraction] = []
        for dur in durations:
            halved: Fraction = dur / 2
            if halved not in VALID_DURATIONS:
                return None
            new_durations_dim.append(halved)
        return TransformResult(
            degrees=degrees,
            durations=tuple(new_durations_dim),
            transform_name="diminution",
            source="",
        )
    if transform == "retrograde":
        return TransformResult(
            degrees=tuple(reversed(degrees)),
            durations=tuple(reversed(durations)),
            transform_name="retrograde",
            source="",
        )
    if transform == "pitch_reversal":
        return TransformResult(
            degrees=tuple(reversed(degrees)),
            durations=durations,
            transform_name="pitch_reversal",
            source="",
        )
    if transform == "retrograde_inversion":
        inv: TransformResult | None = apply_transform(
            degrees=degrees,
            durations=durations,
            transform="inversion",
            pivot_degree=pivot_degree,
        )
        if inv is None:
            return None
        return TransformResult(
            degrees=tuple(reversed(inv.degrees)),
            durations=tuple(reversed(inv.durations)),
            transform_name="retrograde_inversion",
            source="",
        )
    assert False, (
        f"Unknown transform {transform!r}; expected "
        f"inversion|augmentation|diminution|retrograde|retrograde_inversion|pitch_reversal"
    )


def check_metric_accent(
    durations: tuple[Fraction, ...],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> bool:
    """True if the longest duration(s) fall on strong beats (PR-027)."""
    assert len(durations) > 0, "Empty duration sequence"
    max_dur: Fraction = max(durations)
    onsets: list[Fraction] = build_onset_list(durations=list(durations))
    for i, dur in enumerate(durations):
        if dur == max_dur:
            if not is_strong_beat_onset(
                onset=onsets[i] + zone_onset,
                metre=metre,
            ):
                return False
    return True


def generate_cs_kopfmotiv_candidates(
    subject_kopfmotiv_degrees: tuple[int, ...],
    subject_kopfmotiv_durations: tuple[Fraction, ...],
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    brief: object,
    harmonic_slots: list[str],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> list[TransformResult]:
    """Generate CS kopfmotiv candidates by applying transforms in safety order."""
    assert len(subject_kopfmotiv_degrees) > 0, "Empty subject kopfmotiv"
    candidates: list[TransformResult] = []
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    subject_onsets: list[Fraction] = build_onset_list(
        durations=subject_durations,
    )
    strategy_transforms: dict[str, list[str]] = {
        "inverted_redistribution": ["inversion"],
        "inverted_same_rhythm": ["inversion"],
    }
    for strategy_name in TRANSFORM_SAFETY_ORDER:
        transforms: list[str] = strategy_transforms[strategy_name]
        result: TransformResult | None = apply_compound_transform(
            degrees=subject_kopfmotiv_degrees,
            durations=subject_kopfmotiv_durations,
            transforms=transforms,
            pivot_degree=1,
        )
        if result is None:
            continue
        if any(d < CS_MIN_NOTE_DURATION for d in result.durations):
            continue
        if strategy_name == "inverted_redistribution":
            result = _redistribute_rhythm(
                result=result,
                original_durations=subject_kopfmotiv_durations,
            )
            if result is None:
                continue
        if not check_metric_accent(
            durations=result.durations,
            zone_onset=zone_onset,
            metre=metre,
        ):
            continue
        adjusted: TransformResult | None = _adjust_for_consonance(
            result=result,
            subject_degrees=subject_degrees,
            subject_onsets=subject_onsets,
            safe_set=safe_set,
            zone_onset=zone_onset,
            metre=metre,
        )
        if adjusted is None:
            continue
        candidates.append(TransformResult(
            degrees=adjusted.degrees,
            durations=adjusted.durations,
            transform_name=adjusted.transform_name,
            source="subject_kopfmotiv",
        ))
    return candidates


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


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
        adjusted: bool = False
        for delta in (1, -1):
            candidate: int = wrap_degree(d=degrees[i] + delta)
            new_interval: int = (subj_deg - candidate) % 7
            if new_interval not in safe_set:
                continue
            if _preserves_contour(
                degrees=degrees,
                index=i,
                new_value=candidate,
            ):
                degrees[i] = candidate
                adjustments += 1
                adjusted = True
                break
        if not adjusted:
            return None
        if adjustments > max_adjustments:
            return None
    suffix: str = "_adjusted" if adjustments > 0 else ""
    return TransformResult(
        degrees=tuple(degrees),
        durations=result.durations,
        transform_name=result.transform_name + suffix,
        source=result.source,
    )


def _invert_degree(
    d: int,
    pivot: int,
) -> int:
    """Invert degree d around pivot, wrapped to [1, 7]."""
    return ((2 * pivot - d - 1) % 7) + 1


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


def _redistribute_rhythm(
    result: TransformResult,
    original_durations: tuple[Fraction, ...],
) -> TransformResult | None:
    """Redistribute rhythm to create complementary pattern from original."""
    n: int = len(result.degrees)
    if n < 2:
        return result
    total: Fraction = sum(original_durations)
    # Shift durations: make each note the complement of the original
    new_durs: list[Fraction] = []
    for i in range(n):
        # Swap short/long: if original is short, make this long and vice versa
        if original_durations[i] == min(original_durations):
            candidate: Fraction = max(original_durations)
        else:
            candidate = min(original_durations)
        if candidate not in VALID_DURATIONS:
            return None
        new_durs.append(candidate)
    # Scale to match total duration
    current_total: Fraction = sum(new_durs)
    if current_total != total:
        # Fall back to original durations if redistribution doesn't sum
        return TransformResult(
            degrees=result.degrees,
            durations=original_durations,
            transform_name=result.transform_name,
            source=result.source,
        )
    return TransformResult(
        degrees=result.degrees,
        durations=tuple(new_durs),
        transform_name=result.transform_name,
        source=result.source,
    )
