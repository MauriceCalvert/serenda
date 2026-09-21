"""Fragmentation schedule and duration accounting for episode repetitions.

Chooses how many skeleton notes each repetition uses and the beat-aligned
span one statement occupies. Split out of episode_planner for M008 size.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import PairedSkeleton
from episode.rhythm_transform import TransformSpec, apply_transform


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


def _max_planned(
    skeleton: PairedSkeleton,
    transform_schedule: tuple[str, ...],
    metre: tuple[int, int],
) -> Fraction:
    """The MOST of the gap these repetitions can consume -- an upper bound, never a forecast.

    Each repetition advances the cumulative offset by one statement span, except a generic
    (transform-realised) repetition under an augment, which advances two
    (`render_repetition_store._finalise_repetition`). A certified exchange or arpeggio seats
    a certified pair and advances ONE span whatever its transform, so which of the two a
    repetition takes is a render-time decision and no plan can know it. Two spans is
    therefore the bound on any repetition and this sum is the bound on all of them.

    Its ONE use is to size the count so the statements cannot OVERRUN the gap -- the sign of
    #0499's disagreement that leaves a repetition opening at or past the episode's end with
    no span to render in. Being an upper bound it can over-charge, and the slack it leaves is
    exactly what the directed free run-on is for (operator ruling on #0499). This is why the
    same descent, tried BEFORE that ruling, halved the duetto's yield: every one of its new
    refusals was an UNDERFILL, the failure the always-present run-on now makes impossible.
    It decides the COUNT and nothing else -- it no longer decides whether there is a tail,
    and it no longer forces the final statement full."""
    span: Fraction = _statement_span(skeleton=skeleton, metre=metre)
    return sum(
        (span * 2 if name.startswith("augment") else span for name in transform_schedule),
        Fraction(0),
    )


def statement_rhythm(
    *,
    skeleton: PairedSkeleton,
    n_notes: int,
    transform: TransformSpec,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """What one repetition of *n_notes* skeleton notes under *transform* actually SOUNDS as:
    the realised rhythm grid, at onsets from zero so two repetitions are comparable.

    A transform NAME is not a rhythm. Every diminish declines to subdivide a note already
    shorter than its `min_input_duration` (1/8 or 1/4 in `rhythm_transforms.yaml`), so on a
    fragment that is all sixteenths EVERY diminish is the identity and four differently-named
    transforms give one grid (#0413). This is the ledger's unit, and the count's."""
    return apply_transform(
        base_durations=skeleton.upper_durations[:n_notes], transform=transform,
    ).positions
