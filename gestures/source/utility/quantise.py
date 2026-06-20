from fractions import Fraction
from functools import lru_cache
from typing import Tuple
EPSILON: float = 1e-9
SIMPLE_DURATIONS: Tuple[Fraction, ...] = (
    Fraction(1, 1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 8),
    Fraction(1, 16), Fraction(1, 32), Fraction(1, 64),
)
# Careful of rounding from fractions
ALL_DURATIONS: Tuple[Fraction, ...] = SIMPLE_DURATIONS
_ALL_DURATIONS_COMPUTED: Tuple[float, ...] = tuple(float(d) for d in ALL_DURATIONS)
ALL_DURATIONS_FLOAT: Tuple[float, ...] = tuple(sorted(set(_ALL_DURATIONS_COMPUTED), reverse=True))
MIN_DURATION_EXACT: float = ALL_DURATIONS_FLOAT[-1]
MAX_DURATION_EXACT: float = ALL_DURATIONS_FLOAT[0]
MIN_DURATION: float = MIN_DURATION_EXACT
MAX_DURATION: float = MAX_DURATION_EXACT

@lru_cache(maxsize=1024)
def _build_onset_lattice(
        time_num: int,
        time_den: int,
        num_bars: int
) -> Tuple[float, ...]:
    """
    Generate all valid note onset positions for a given meter using BFS.
    Args:
        time_num: Numerator of time signature (beats per bar)
        time_den: Denominator of time signature (beat unit)
        num_bars: Number of bars to generate lattice for
    Returns:
        Sorted tuple of all reachable onset positions in whole notes
    """
    assert time_num > 0 and time_den > 0 and num_bars > 0
    bar_length: float = float(time_num) / float(time_den)
    max_offset: float = float(num_bars) * bar_length
    onsets: set[float] = set()
    queue: list[float] = [0.0]
    i: int
    while queue:
        current: float = queue.pop(0)
        key: float = round(current / EPSILON) * EPSILON
        if key in onsets:
            continue
        onsets.add(key)
        if key > max_offset:
            continue
        d: float
        for d in ALL_DURATIONS_FLOAT:
            next_pos: float = current + d
            if next_pos <= max_offset + EPSILON:
                next_key: float = round(next_pos / EPSILON) * EPSILON
                if next_key not in onsets:
                    queue.append(next_pos)
    return tuple(sorted(onsets))

def quantise_duration(
        duration: float
) -> float:
    """
    Snap duration to nearest simple binary value.
    Args:
        duration: Raw duration value(s) in whole notes
    Returns:
        Quantized duration(s) from vocabulary, same type as input
    """
    dur_clamped: float = max(MIN_DURATION, min(float(duration), MAX_DURATION))
    result: float = min(ALL_DURATIONS_FLOAT, key=lambda x: abs(dur_clamped - x))
    return result

def quantise_offset(
        offset: float,
        time_num: int = 4,
        time_den: int = 4
) -> float:
    """
    Snap offset to nearest valid onset position in the meter's lattice.
    Args:
        offset: Raw onset time(s) in whole notes (can be negative for pickups)
        time_num: Numerator of time signature
        time_den: Denominator of time signature
    Returns:
        Quantized offset(s) aligned to onset lattice, same type as input
    """
    assert time_num > 0 and time_den > 0
    bar_length: float = float(time_num) / float(time_den)
    lattice_bars: int = 4
    base_lattice: Tuple[float, ...] = _build_onset_lattice(time_num, time_den, lattice_bars)
    offset_val: float = float(offset)
    bar_idx: int = int(offset_val / bar_length)
    candidates: list[float] = []
    for delta in [-1, 0, 1]:
        bar_offset: float = float(bar_idx + delta) * bar_length
        for pos in base_lattice:
            candidates.append(pos + bar_offset)
    result: float = min(candidates, key=lambda x: abs(offset_val - x))
    return result

def quantise_note(
        start_offset: float,
        duration: float,
        time_num: int = 4,
        time_den: int = 4
) -> Tuple[float, float]:
    """
    Quantize both onset and duration of a note independently.
    Args:
        start_offset: Raw note onset in whole notes
        duration: Raw note duration in whole notes
        time_num: Numerator of time signature
        time_den: Denominator of time signature
    Returns:
        Tuple of (quantized_start, quantized_duration) in whole notes
    """
    assert time_num > 0 and time_den > 0 and duration > 0
    quantized_start: float = float(quantise_offset(start_offset, time_num, time_den))
    quantized_duration: float = float(quantise_duration(duration))
    return quantized_start, quantized_duration
