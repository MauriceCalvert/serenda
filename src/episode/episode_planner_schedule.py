"""Fragmentation schedule and duration accounting for episode repetitions.

Chooses how many skeleton notes each repetition uses, the beat-aligned
span one statement occupies, and the total duration a plan consumes.
Split out of episode_planner for M008 size.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import PairedSkeleton


# ---------------------------------------------------------------------------
# Fragmentation schedule
# ---------------------------------------------------------------------------


def _min_upper_for_lower_two(skeleton: PairedSkeleton) -> int:
    """Minimum upper note count whose time span covers >= 2 lower notes.

    Without this, aggressive fragmentation can produce a time span
    shorter than the lower voice's first note, leaving the solver with
    a single-note lower voice and no melodic motion (knot stasis).
    """
    lower_onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for d in skeleton.lower_durations:
        lower_onsets.append(pos)
        pos += d

    # We need the upper span to reach at least the onset of the 2nd lower note
    if len(lower_onsets) < 2:
        return len(skeleton.upper_degrees)

    target: Fraction = lower_onsets[1]
    cumulative: Fraction = Fraction(0)
    for i, dur in enumerate(skeleton.upper_durations):
        cumulative += dur
        if cumulative > target:
            return i + 1
    return len(skeleton.upper_degrees)


FRAGMENTATION_TENSION_THRESHOLD: float = 0.6


def _compute_fragmentation_schedule(
    skeleton: PairedSkeleton,
    repetition_count: int,
    scope: str,
    tension: float = 0.0,
) -> tuple[int, ...]:
    """Return one integer per repetition: skeleton notes to use.

    - First repetition: full skeleton.
    - Middle repetitions: full skeleton.
    - Last 1-2 repetitions (n_reps >= 3): fragmented to max(2, len // 2),
      but never below the minimum that gives the lower voice >= 2 notes.
    - n_reps >= 4, scope "extended": penultimate stays full (for augmentation).
    - Tension acceleration (v1.1 item 3b): at tension >=
      FRAGMENTATION_TENSION_THRESHOLD every repetition after the first
      is fragmented -- shorter cells, more frequent restarts, rising
      urgency toward the climax.
    """
    full: int = len(skeleton.upper_degrees)
    min_for_lower: int = _min_upper_for_lower_two(skeleton=skeleton)
    fragmented: int = max(2, full // 2, min_for_lower)

    if repetition_count <= 0:
        return ()

    if repetition_count == 1:
        return (full,)

    if tension >= FRAGMENTATION_TENSION_THRESHOLD and repetition_count >= 2:
        return (full,) + (fragmented,) * (repetition_count - 1)

    if repetition_count == 2:
        return (full, full)

    # n_reps >= 3
    schedule: list[int] = [full] * repetition_count

    # Last rep is always fragmented
    schedule[-1] = fragmented

    # n_reps >= 4: penultimate also fragmented, unless extended scope
    if repetition_count >= 4 and scope != "extended":
        schedule[-2] = fragmented

    return tuple(schedule)


# ---------------------------------------------------------------------------
# Duration accounting
# ---------------------------------------------------------------------------


def _statement_span(
    skeleton: PairedSkeleton,
    metre: tuple[int, int],
) -> Fraction:
    """Skeleton duration rounded up to the next beat.

    Every repetition occupies this metrically regular span so that
    repetition boundaries fall on beats, not between them.
    """
    beat: Fraction = Fraction(1, metre[1])
    raw: Fraction = skeleton.total_duration
    remainder: Fraction = raw % beat
    if remainder == Fraction(0):
        return raw
    return raw + (beat - remainder)


def _compute_total_planned(
    skeleton: PairedSkeleton,
    frag_schedule: tuple[int, ...],
    transform_schedule: tuple[str, ...],
    metre: tuple[int, int],
) -> Fraction:
    """Total duration consumed by all repetitions (beat-aligned spans)."""
    span: Fraction = _statement_span(skeleton=skeleton, metre=metre)
    total: Fraction = Fraction(0)
    for r in range(len(frag_schedule)):
        if transform_schedule[r].startswith("augment"):
            total += span * 2
        else:
            total += span
    return total
