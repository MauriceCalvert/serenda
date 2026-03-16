"""Rhythm pattern enumeration for the subject generator pipeline."""

from fractions import Fraction
from math import ceil

from src.subject_generator.sg_constants import (
    SUBJECT_MAX_DURATION,
    VALID_DURATIONS,
)
from src.subject_generator.sg_metre import (
    bar_length as compute_bar_length,
    is_strong_beat_onset,
)


# Durations sorted descending for partition enumeration.
_SORTED_DURATIONS: list[Fraction] = sorted(
    (d for d in VALID_DURATIONS if d <= SUBJECT_MAX_DURATION),
    reverse=True,
)

# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _derive_zone_note_counts(
    zone_duration: Fraction,
    notes_per_bar: tuple[int, int],
    bl: Fraction,
) -> tuple[int, int]:
    """Derive (min_notes, max_notes) for a zone from the per-bar target."""
    ratio: float = float(zone_duration / bl)
    n_min: int = max(1, round(notes_per_bar[0] * ratio))
    n_max: int = max(n_min, ceil(notes_per_bar[1] * ratio))
    return (n_min, n_max)


def _order_kadenz(
    multiset: list[Fraction],
) -> list[Fraction]:
    """Kadenz ordering: durations increase toward the end (broadening)."""
    return sorted(multiset)


def _order_kopfmotiv(
    multiset: list[Fraction],
) -> list[list[Fraction]]:
    """Kopfmotiv orderings: long-opening (longest first) + uniform if applicable."""
    patterns: list[list[Fraction]] = []
    # Long-opening: longest note first, rest sorted ascending.
    longest: Fraction = max(multiset)
    remaining: list[Fraction] = list(multiset)
    remaining.remove(longest)
    patterns.append([longest] + sorted(remaining))
    # Uniform: all equal — only if the multiset is actually uniform.
    if len(set(multiset)) == 1:
        uniform: list[Fraction] = list(multiset)
        if uniform not in patterns:
            patterns.append(uniform)
    return patterns


def _order_fortspinnung(
    multiset: list[Fraction],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> list[list[Fraction]]:
    """Fortspinnung orderings: longer notes on strong beats (pillar character)."""
    patterns: list[list[Fraction]] = []
    # Sort descending: place longest durations at earliest strong-beat positions.
    descending: list[Fraction] = sorted(multiset, reverse=True)
    patterns.append(descending)
    # Also emit ascending (shortest first) if different.
    ascending: list[Fraction] = sorted(multiset)
    if ascending != descending:
        patterns.append(ascending)
    # Uniform is always included if it differs.
    if len(set(multiset)) == 1:
        uniform: list[Fraction] = list(multiset)
        if uniform not in patterns:
            patterns.append(uniform)
    return patterns


def _partition_zone(
    zone_duration: Fraction,
    n_notes: int,
    max_duration: Fraction = SUBJECT_MAX_DURATION,
) -> list[list[Fraction]]:
    """Return all multisets of n_notes valid durations summing to zone_duration.

    Each multiset is returned sorted in non-increasing order (canonical form).
    """
    assert n_notes >= 1
    assert zone_duration > Fraction(0)
    results: list[list[Fraction]] = []
    _partition_recurse(
        remaining=zone_duration,
        notes_left=n_notes,
        max_dur=max_duration,
        current=[],
        results=results,
    )
    return results


def _partition_recurse(
    remaining: Fraction,
    notes_left: int,
    max_dur: Fraction,
    current: list[Fraction],
    results: list[list[Fraction]],
) -> None:
    """Recursive constrained partition in non-increasing order."""
    if notes_left == 0:
        if remaining == Fraction(0):
            results.append(list(current))
        return
    # Upper bound: cannot exceed remaining, max_dur, or previous element.
    upper: Fraction = min(remaining, max_dur)
    if current:
        upper = min(upper, current[-1])
    # Lower bound: remaining notes each need at least the smallest valid duration.
    smallest: Fraction = _SORTED_DURATIONS[-1]
    lower: Fraction = remaining - (notes_left - 1) * upper
    if lower < smallest:
        lower = smallest
    for dur in _SORTED_DURATIONS:
        if dur > upper:
            continue
        if dur < lower:
            break
        # Check: can the remaining (notes_left - 1) notes fill (remaining - dur)?
        leftover: Fraction = remaining - dur
        if leftover < Fraction(0):
            continue
        if notes_left > 1:
            max_next: Fraction = min(dur, leftover)
            min_fill: Fraction = smallest * (notes_left - 1)
            max_fill: Fraction = max_next * (notes_left - 1)
            if leftover < min_fill or leftover > max_fill:
                continue
        current.append(dur)
        _partition_recurse(
            remaining=leftover,
            notes_left=notes_left - 1,
            max_dur=max_dur,
            current=current,
            results=results,
        )
        current.pop()


# ---------------------------------------------------------------------------
# Public API (alphabetical)
# ---------------------------------------------------------------------------


def score_rhythmic_complementarity(
    fixed_durations: list[list[Fraction]],
    cs_durations: list[Fraction],
    zone_onset: Fraction,
) -> float:
    """Score how rhythmically complementary a CS rhythm is against fixed voices.

    Returns float in [0.0, 1.0]. Higher = more CS onsets fall between
    fixed-voice onsets (better rhythmic independence).
    """
    # Compute CS onsets (cumulative sums from zone_onset).
    cs_onsets: list[Fraction] = []
    pos: Fraction = zone_onset
    for dur in cs_durations:
        cs_onsets.append(pos)
        pos += dur

    # Exclude the first CS onset (always equals zone_onset).
    non_trivial: list[Fraction] = cs_onsets[1:]
    if len(non_trivial) == 0:
        return 0.0

    # Union all fixed-voice onsets.
    fixed_onsets: set[Fraction] = set()
    for voice_durs in fixed_durations:
        onset: Fraction = zone_onset
        for dur in voice_durs:
            fixed_onsets.add(onset)
            onset += dur

    # Score = fraction of non-trivial CS onsets NOT in fixed_onsets.
    non_coincident: int = sum(
        1 for o in non_trivial if o not in fixed_onsets
    )
    return non_coincident / len(non_trivial)


def classify_beats(
    durations: list[Fraction],
    zone_onset: Fraction,
    metre: tuple[int, int],
) -> tuple[list[int], list[int]]:
    """Classify note onsets as strong or weak beats.

    Returns (strong_indices, weak_indices) -- disjoint lists of indices
    into durations.
    """
    strong: list[int] = []
    weak: list[int] = []
    onset: Fraction = zone_onset
    for i in range(len(durations)):
        if is_strong_beat_onset(onset=onset, metre=metre):
            strong.append(i)
        else:
            weak.append(i)
        onset += durations[i]
    return (strong, weak)


def enumerate_rhythm_patterns(
    zone_duration: Fraction,
    metre: tuple[int, int],
    zone_onset: Fraction,
    zone: str,
    notes_per_bar: tuple[int, int],
    bl: Fraction,
) -> list[list[Fraction]]:
    """Enumerate all valid rhythm patterns for a zone via duration partitioning.

    Returns a list of patterns, where each pattern is a list of Fraction
    durations summing exactly to zone_duration.
    """
    assert zone_duration > Fraction(0), (
        f"zone_duration must be positive, got {zone_duration}"
    )
    assert notes_per_bar[0] >= 1 and notes_per_bar[1] >= notes_per_bar[0], (
        f"notes_per_bar must be (min, max) with min >= 1, got {notes_per_bar}"
    )
    n_min, n_max = _derive_zone_note_counts(
        zone_duration=zone_duration,
        notes_per_bar=notes_per_bar,
        bl=bl,
    )
    seen: set[tuple[Fraction, ...]] = set()
    result: list[list[Fraction]] = []
    for n in range(n_min, n_max + 1):
        multisets: list[list[Fraction]] = _partition_zone(
            zone_duration=zone_duration,
            n_notes=n,
        )
        for ms in multisets:
            if zone == "kopfmotiv":
                orderings: list[list[Fraction]] = _order_kopfmotiv(multiset=ms)
            elif zone == "kadenz":
                orderings = [_order_kadenz(multiset=ms)]
            else:
                orderings = _order_fortspinnung(
                    multiset=ms,
                    zone_onset=zone_onset,
                    metre=metre,
                )
            for pattern in orderings:
                key: tuple[Fraction, ...] = tuple(pattern)
                if key in seen:
                    continue
                seen.add(key)
                assert sum(pattern) == zone_duration
                for dur in pattern:
                    assert dur in VALID_DURATIONS, (
                        f"Duration {dur} not in VALID_DURATIONS"
                    )
                result.append(pattern)
    return result
