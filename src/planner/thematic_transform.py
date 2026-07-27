"""Thematic transformation utilities for baroque motivic development.

Provides the five standard baroque transformations (identity, inversion,
retrograde, diminution, augmentation) on abstract interval patterns, plus
pattern extraction from serenda degree sequences and pattern realisation back
to degree sequences.

All functions operate on IntervalPattern, which stores signed diatonic steps
and durations.  No MIDI or key resolution is performed here -- that is the
caller's responsibility.  Its only dependency outside the standard library is
the composition duration vocabulary (L006), which the duration transforms guard
against leaving.

Augmentation and diminution used to consult a private ten-value duration list
that additionally admitted 1/32, 3/32, 3/4 and 1/1 -- values L006 forbids -- and
SNAPPED to the nearest member when a doubling or halving left it.  Both halves of
that were wrong (#0195, operator ruling 2026-07-27): the list is now the shared
VALID_DURATIONS, and a transform that would leave it is REFUSED at source rather
than nudged back in.  Snapping is a fixer: halving a dotted quaver used to yield
3/32, which is off the 1/16 composed grid, and snapping that to the nearest legal
value would retime the material at a 1:3 ratio while calling it diminution.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.constants import VALID_DURATIONS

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

    Refuses at source a pattern whose doubling would leave VALID_DURATIONS
    (falsifiable guard for L006; pre-check with ``can_augment``).
    """
    assert can_augment(pattern), (
        f"augmenting durations {_all_durations(pattern)} would leave "
        f"VALID_DURATIONS {sorted(VALID_DURATIONS)} -- the longest composed value "
        f"is a minim, and 3/4 and 1/1 are cadence-only broadenings, not composed "
        f"values.  The caller must pick a figure the material supports; consult "
        f"can_augment first."
    )
    new_intervals: tuple[tuple[int, Fraction], ...] = tuple(
        (step, dur * 2) for step, dur in pattern.intervals
    )
    return IntervalPattern(
        intervals=new_intervals, start_duration=pattern.start_duration * 2,
    )


def can_augment(pattern: IntervalPattern) -> bool:
    """True iff doubling every duration lands inside VALID_DURATIONS (L006).

    The NON-throwing pre-check for ``augment``.  A pattern carrying a minim
    cannot augment (1/1 is not composed), and neither can one carrying a dotted
    crotchet (3/4 is a cadence-only broadening).
    """
    return all(dur * 2 in VALID_DURATIONS for dur in _all_durations(pattern))


def can_diminish(pattern: IntervalPattern) -> bool:
    """True iff halving every duration lands inside VALID_DURATIONS (L006).

    The NON-throwing pre-check for ``diminish``.  Note this is STRICTER than
    ``dur >= 1/8``: a dotted quaver (3/16) clears that bar and still halves to
    3/32, which is off the 1/16 composed grid (#0195).
    """
    return all(dur / 2 in VALID_DURATIONS for dur in _all_durations(pattern))


def diminish(pattern: IntervalPattern) -> IntervalPattern:
    """Halve every duration.  Intervals unchanged.

    Refuses at source a pattern whose halving would leave VALID_DURATIONS
    (falsifiable guard for L006; pre-check with ``can_diminish``).
    """
    assert can_diminish(pattern), (
        f"diminishing durations {_all_durations(pattern)} would leave "
        f"VALID_DURATIONS {sorted(VALID_DURATIONS)} -- below the 1/16 composed "
        f"grid, or off it entirely (a dotted quaver halves to 3/32).  The caller "
        f"must pick a figure the material supports; consult can_diminish first."
    )
    new_intervals: tuple[tuple[int, Fraction], ...] = tuple(
        (step, dur / 2) for step, dur in pattern.intervals
    )
    return IntervalPattern(
        intervals=new_intervals, start_duration=pattern.start_duration / 2,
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
    """Realise an IntervalPattern as (degrees, durations) using serenda 1-based degrees.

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


def _all_durations(pattern: IntervalPattern) -> tuple[Fraction, ...]:
    """Every duration the pattern carries: the start note plus one per interval."""
    return (pattern.start_duration,) + tuple(dur for _, dur in pattern.intervals)
