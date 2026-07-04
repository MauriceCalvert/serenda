"""CS kopfmotiv candidate generation from subject material."""

from fractions import Fraction

from theory.sg_constants import (
    CS_MIN_NOTE_DURATION,
    TRANSFORM_SAFETY_ORDER,
    VALID_DURATIONS,
)
from theory.harmony import combined_safe_intervals
from theory.metre import (
    build_onset_list,
    is_strong_beat_onset,
)

from subject_generator.transform_result import TransformResult
from subject_generator.transform_catalogue import apply_compound_transform
from subject_generator.transform_consonance import _adjust_for_consonance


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
