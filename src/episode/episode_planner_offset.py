"""Rhythmic offset for the lower skeleton voice.

Chooses the metrically valid temporal displacement of the lower voice that
minimises shared onsets with the upper voice (maximal rhythmic
independence).  Split out of episode_planner for M008 size.
"""
from __future__ import annotations

from fractions import Fraction


def _onset_list(durations: tuple[Fraction, ...]) -> frozenset[Fraction]:
    """Return the set of onset positions for a duration sequence."""
    onsets: set[Fraction] = set()
    pos: Fraction = Fraction(0)
    for d in durations:
        onsets.add(pos)
        pos += d
    return frozenset(onsets)


def _best_rhythmic_offset(
    upper_durations: tuple[Fraction, ...],
    lower_durations: tuple[Fraction, ...],
    metre: tuple[int, int],
) -> Fraction:
    """Choose the metrically valid offset that maximises rhythmic independence.

    Tests every metric subdivision (beat, half-beat) up to half the
    skeleton duration.  Picks the offset with the fewest shared onsets
    between the upper and offset-lower attack patterns.  Falls back to
    the beat unit if all offsets tie.
    """
    beat: Fraction = Fraction(1, metre[1])
    half_beat: Fraction = beat / 2
    half_skel: Fraction = sum(upper_durations, Fraction(0)) / 2

    upper_onsets: frozenset[Fraction] = _onset_list(durations=upper_durations)

    candidates: list[Fraction] = []
    pos: Fraction = half_beat
    max_iterations: int = 50
    iteration: int = 0
    while pos <= half_skel and iteration < max_iterations:
        candidates.append(pos)
        pos += half_beat
        iteration += 1

    # Always include at least the beat unit
    if not candidates:
        candidates.append(beat)

    best_offset: Fraction = candidates[0]
    best_shared: int = len(upper_onsets)  # worst case: all shared

    for offset in candidates:
        shifted_lower: frozenset[Fraction] = frozenset(
            o + offset for o in _onset_list(durations=lower_durations)
        )
        shared: int = len(upper_onsets & shifted_lower)
        if shared < best_shared:
            best_shared = shared
            best_offset = offset

    return best_offset
