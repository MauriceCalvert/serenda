import logging

from common.domain import ResolvedBrief, GeneratedSubjectPair
from theory.sg_constants import MAJOR_SEMITONES, MINOR_SEMITONES


_logger: logging.Logger = logging.getLogger(__name__)

# Melodic quality penalty constants.
MELODIC_PENALTY_PER_FAULT: float = 0.1
MAX_CONSECUTIVE_SAME_DIR_STEPS: int = 4
MIN_RANGE_SEMITONES: int = 4

# Interval leap threshold (diatonic steps; fourth or larger).
_LEAP_THRESHOLD: int = 3
# Augmented-second semitone span across a single diatonic step.
_AUGMENTED_SECOND_SEMITONES: int = 3


def semitone_for_degree(degree: int, mode: str) -> int:
    """Semitone offset from tonic for a diatonic degree."""
    table: dict[int, int] = MAJOR_SEMITONES if mode == "major" else MINOR_SEMITONES
    return table[degree]


def _direction(interval_diatonic: int) -> int:
    """Return +1/-1/0 for an ascending/descending/repeated diatonic interval."""
    if interval_diatonic > 0:
        return 1
    if interval_diatonic < 0:
        return -1
    return 0


def _augmented_second_penalty(degrees: list[int], i: int, mode: str) -> int:
    """Penalty for an unresolved augmented second at position i (0 or 1)."""
    d_prev: int = degrees[i - 1]
    d_curr: int = degrees[i]
    interval_diatonic: int = d_curr - d_prev
    st_prev: int = semitone_for_degree(degree=d_prev, mode=mode)
    st_curr: int = semitone_for_degree(degree=d_curr, mode=mode)
    semitone_interval: int = abs(st_curr - st_prev)
    abs_diatonic: int = abs(interval_diatonic)
    if not (abs_diatonic == 1 and semitone_interval == _AUGMENTED_SECOND_SEMITONES):
        return 0
    # Check if resolved by step.
    if i + 1 < len(degrees):
        next_interval: int = abs(degrees[i + 1] - d_curr)
        return 1 if next_interval > 1 else 0
    return 1


def _consecutive_leap_penalty(degrees: list[int], i: int, curr_dir: int) -> int:
    """Penalty for consecutive same-direction leaps of a fourth or larger."""
    interval_diatonic: int = degrees[i] - degrees[i - 1]
    abs_diatonic: int = abs(interval_diatonic)
    if not (abs_diatonic >= _LEAP_THRESHOLD and i >= 2):
        return 0
    prev_interval_diatonic: int = degrees[i - 1] - degrees[i - 2]
    if abs(prev_interval_diatonic) < _LEAP_THRESHOLD:
        return 0
    prev_leap_dir: int = 1 if prev_interval_diatonic > 0 else -1
    return 1 if prev_leap_dir == curr_dir else 0


def _monotony_penalty(consecutive_same_dir: int) -> tuple[int, int]:
    """Return (penalty, reset_count) for over-long same-direction runs."""
    if consecutive_same_dir > MAX_CONSECUTIVE_SAME_DIR_STEPS:
        return 1, 0
    return 0, consecutive_same_dir


def _interval_penalties(degrees: list[int], mode: str) -> int:
    """Accumulate all per-interval penalties across the degree sequence."""
    penalties: int = 0
    consecutive_same_dir: int = 0
    prev_dir: int = 0
    for i in range(1, len(degrees)):
        interval_diatonic: int = degrees[i] - degrees[i - 1]
        curr_dir: int = _direction(interval_diatonic=interval_diatonic)
        # Consecutive same-direction steps (monotony).
        if curr_dir != 0 and curr_dir == prev_dir:
            consecutive_same_dir += 1
        else:
            consecutive_same_dir = 1 if curr_dir != 0 else 0
        monotony_delta, consecutive_same_dir = _monotony_penalty(
            consecutive_same_dir=consecutive_same_dir,
        )
        penalties += monotony_delta
        penalties += _augmented_second_penalty(degrees=degrees, i=i, mode=mode)
        penalties += _consecutive_leap_penalty(
            degrees=degrees, i=i, curr_dir=curr_dir,
        )
        prev_dir = curr_dir
    return penalties


def _range_penalty(degrees: list[int], mode: str) -> int:
    """Penalty for a too-narrow overall pitch range (0 or 1)."""
    semitones_all: list[int] = [
        semitone_for_degree(degree=d, mode=mode) for d in degrees
    ]
    pitch_range: int = max(semitones_all) - min(semitones_all)
    return 1 if pitch_range < MIN_RANGE_SEMITONES else 0


def score_melodic_quality(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Heuristic melodic quality score. Penalises augmented intervals, consecutive leaps, etc."""
    degrees: list[int] = pair.subject_degrees
    mode: str = brief.mode
    penalties: int = _interval_penalties(degrees=degrees, mode=mode)
    penalties += _range_penalty(degrees=degrees, mode=mode)
    result: float = max(1.0 - penalties * MELODIC_PENALTY_PER_FAULT, 0.0)
    return result
