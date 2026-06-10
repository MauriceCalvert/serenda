"""Thematic transformation utilities for baroque motivic development.

Provides the five standard baroque transformations (identity, inversion,
retrograde, diminution, augmentation) on abstract interval patterns, plus
pattern extraction from bravi degree sequences and pattern realisation back
to degree sequences.

All functions operate on IntervalPattern, which stores signed diatonic steps
and durations.  No MIDI or key resolution is performed here -- that is the
caller's responsibility.  This module has no dependencies outside the standard
library.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

# ---------------------------------------------------------------------------
# Constants (L002)
# ---------------------------------------------------------------------------

VALID_DURATIONS_SORTED: tuple[Fraction, ...] = tuple(sorted({
    Fraction(1, 32),
    Fraction(3, 32),
    Fraction(1, 16),
    Fraction(3, 16),
    Fraction(1, 8),
    Fraction(3, 8),
    Fraction(1, 4),
    Fraction(3, 4),
    Fraction(1, 2),
    Fraction(1, 1),
}))

# ---------------------------------------------------------------------------
# Data types
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class IntervalPattern:
    """Ordered interval pattern extracted from a melodic line.

    intervals: sequence of (signed_diatonic_step, duration) pairs, one per
        note after the first.  Positive step = ascending, negative = descending,
        0 = repeated note.  Duration is the target note's own duration.
    start_duration: duration of the first note (has no preceding interval).
    """

    intervals:      tuple[tuple[int, Fraction], ...]
    start_duration: Fraction

# ---------------------------------------------------------------------------
# Public transforms (alphabetical)
# ---------------------------------------------------------------------------


def augment(pattern: IntervalPattern) -> IntervalPattern:
    """Double every duration.  Intervals unchanged.

    Durations that double to a value outside VALID_DURATIONS_SORTED are
    clamped to the nearest valid duration.
    """
    new_start: Fraction = _nearest_valid_duration(dur=pattern.start_duration * 2)
    new_intervals: tuple[tuple[int, Fraction], ...] = tuple(
        (step, _nearest_valid_duration(dur=dur * 2))
        for step, dur in pattern.intervals
    )
    return IntervalPattern(intervals=new_intervals, start_duration=new_start)


def diminish(pattern: IntervalPattern) -> IntervalPattern:
    """Halve every duration.  Intervals unchanged.

    Durations that halve to a value outside VALID_DURATIONS_SORTED are
    clamped to the nearest valid duration.
    """
    new_start: Fraction = _nearest_valid_duration(dur=pattern.start_duration / 2)
    new_intervals: tuple[tuple[int, Fraction], ...] = tuple(
        (step, _nearest_valid_duration(dur=dur / 2))
        for step, dur in pattern.intervals
    )
    return IntervalPattern(intervals=new_intervals, start_duration=new_start)


def extract_interval_pattern(
    degrees:   list[int],
    durations: list[Fraction],
) -> IntervalPattern:
    """Build an IntervalPattern from a bravi 1-based degree sequence.

    degrees:   1-based diatonic degrees (tonic=1 through 7).
    durations: whole-note durations, one per note.

    Returns an IntervalPattern with signed diatonic steps (degree[i+1] -
    degree[i]), where steps crossing an octave boundary (e.g. 7->1) are
    computed modulo 7 with sign preserved.
    """
    assert len(degrees) >= 2, (
        f"Need at least 2 notes for an interval pattern, got {len(degrees)}."
    )
    assert len(degrees) == len(durations), (
        f"degrees ({len(degrees)}) and durations ({len(durations)}) must have equal length."
    )
    intervals: list[tuple[int, Fraction]] = []
    for i in range(len(degrees) - 1):
        raw_step: int = degrees[i + 1] - degrees[i]
        # normalise to range [-3, 4] to reflect the shortest diatonic path
        while raw_step > 4:
            raw_step -= 7
        while raw_step < -3:
            raw_step += 7
        intervals.append((raw_step, durations[i + 1]))
    return IntervalPattern(
        intervals=tuple(intervals),
        start_duration=durations[0],
    )


def invert(pattern: IntervalPattern) -> IntervalPattern:
    """Negate every interval sign.  Durations unchanged.

    Diatonic inversion: (+2, 1/4) becomes (-2, 1/4).
    """
    new_intervals: tuple[tuple[int, Fraction], ...] = tuple(
        (-step, dur) for step, dur in pattern.intervals
    )
    return IntervalPattern(intervals=new_intervals, start_duration=pattern.start_duration)


def realise_pattern(
    pattern:        IntervalPattern,
    start_degree:   int,
) -> tuple[list[int], list[Fraction]]:
    """Realise an IntervalPattern as (degrees, durations) using bravi 1-based degrees.

    Walks diatonic steps from start_degree, wrapping within 1-7.
    Returns a pair of lists with the same length (number of notes).
    """
    assert 1 <= start_degree <= 7, (
        f"start_degree must be in [1, 7], got {start_degree}."
    )
    degrees:   list[int]      = [start_degree]
    durations: list[Fraction] = [pattern.start_duration]
    current: int = start_degree
    for signed_step, dur in pattern.intervals:
        nxt: int = current + signed_step
        # wrap into [1, 7]
        while nxt > 7:
            nxt -= 7
        while nxt < 1:
            nxt += 7
        degrees.append(nxt)
        durations.append(dur)
        current = nxt
    return degrees, durations


def retrograde(pattern: IntervalPattern) -> IntervalPattern:
    """Reverse the note sequence.

    Reversing note order negates every interval's direction.
    """
    all_durations: list[Fraction] = [pattern.start_duration] + [
        dur for _, dur in pattern.intervals
    ]
    rev_durations: list[Fraction] = list(reversed(all_durations))
    rev_steps: list[int] = [-(step) for step, _ in reversed(pattern.intervals)]
    new_intervals: tuple[tuple[int, Fraction], ...] = tuple(
        (step, dur) for step, dur in zip(rev_steps, rev_durations[1:])
    )
    return IntervalPattern(intervals=new_intervals, start_duration=rev_durations[0])


def total_duration(pattern: IntervalPattern) -> Fraction:
    """Sum of all note durations in an IntervalPattern."""
    return pattern.start_duration + sum(dur for _, dur in pattern.intervals)


def transpose(pattern: IntervalPattern) -> IntervalPattern:
    """Identity transformation (no-op).

    Transposition is achieved at realisation time by choosing a different
    start_degree in realise_pattern.
    """
    return pattern

# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _nearest_valid_duration(dur: Fraction) -> Fraction:
    """Return the nearest duration in VALID_DURATIONS_SORTED to dur."""
    return min(VALID_DURATIONS_SORTED, key=lambda v: abs(v - dur))
