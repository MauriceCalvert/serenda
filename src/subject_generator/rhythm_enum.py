"""Rhythm pattern enumeration for the subject generator pipeline."""

import logging
from fractions import Fraction
from math import ceil
from pathlib import Path

import yaml

from subject_generator.constants import (
    FORT_MIN_NOTES,
    KAD_MIN_NOTES,
    KM_MAX_NOTES_OFFSET,
    KM_MIN_NOTES,
    MIN_CLOSING_DURATION,
    VALID_DURATIONS,
)
from subject_generator.metre import (
    bar_length as compute_bar_length,
    is_strong_beat_onset,
)
from common.constants import _ROOT

_logger: logging.Logger = logging.getLogger(__name__)

_KM_TEMPLATES_PATH: Path = _ROOT / "data" / "rhetoric" / "km_rhythm_templates.yaml"
_km_templates_cache: dict[str, list[list[Fraction]]] | None = None


def _load_km_templates() -> dict[str, list[list[Fraction]]]:
    """Load and cache curated kopfmotiv rhythm templates from YAML."""
    global _km_templates_cache
    if _km_templates_cache is not None:
        return _km_templates_cache

    assert _KM_TEMPLATES_PATH.exists(), (
        f"km_rhythm_templates.yaml not found at {_KM_TEMPLATES_PATH}"
    )
    with open(_KM_TEMPLATES_PATH, encoding="utf-8") as fh:
        raw: dict[str, list[list[str]]] = yaml.safe_load(fh)

    assert isinstance(raw, dict), (
        f"km_rhythm_templates.yaml must be a dict, got {type(raw).__name__}"
    )
    result: dict[str, list[list[Fraction]]] = {}
    for archetype, patterns in raw.items():
        assert isinstance(patterns, list), (
            f"km_rhythm_templates[{archetype!r}] must be a list"
        )
        parsed: list[list[Fraction]] = []
        for pat in patterns:
            assert isinstance(pat, list), (
                f"Each pattern in {archetype!r} must be a list of duration strings"
            )
            fracs: list[Fraction] = [Fraction(d) for d in pat]
            for f in fracs:
                assert f in VALID_DURATIONS, (
                    f"Duration {f} in {archetype!r} template not in VALID_DURATIONS"
                )
            parsed.append(fracs)
        result[archetype] = parsed
    _km_templates_cache = result
    return result


# Durations sorted descending for partition enumeration.
_SORTED_DURATIONS: list[Fraction] = sorted(VALID_DURATIONS, reverse=True)

# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


MAX_CONSECUTIVE_SAME_DURATION: int = 3


def _has_duration_run(
    pattern: list[Fraction],
    max_run: int = MAX_CONSECUTIVE_SAME_DURATION,
) -> bool:
    """Return True if the pattern has more than max_run consecutive identical durations."""
    run: int = 1
    for i in range(1, len(pattern)):
        if pattern[i] == pattern[i - 1]:
            run += 1
            if run > max_run:
                return True
        else:
            run = 1
    return False


def _undotted(dur: Fraction) -> Fraction:
    """The undotted base value of a duration.

    Dotted durations have numerator 3: 3/8 (dotted crotchet),
    3/16 (dotted quaver), 3/32 (dotted semiquaver).  The undotted
    base is 2/3 of the dotted value: 3/8 -> 1/4, 3/16 -> 1/8.
    Simple durations return unchanged.
    """
    if dur.numerator == 3:
        return Fraction(dur.denominator // 2, dur.denominator)
    return dur


def _check_grid_alignment(
    pattern: list[Fraction],
    zone_onset: Fraction,
    bl: Fraction,
) -> bool:
    """Every note onset must fall on its own undotted grid,
    and no note may cross a bar boundary.

    A dotted quaver (3/16) must start on the quaver (1/8) grid.
    A plain semiquaver (1/16) must start on the semiquaver grid.
    This prevents dotted durations from pushing subsequent notes
    onto subdivisions finer than their notated value requires.
    """
    onset: Fraction = zone_onset
    for dur in pattern:
        grid: Fraction = _undotted(dur=dur)
        if onset % grid != 0:
            return False
        bar_pos: Fraction = onset % bl
        if bar_pos + dur > bl:
            return False
        onset += dur
    return True


def _collect_sums(
    notes_left: int,
    max_dur: Fraction,
    current_sum: Fraction,
    km_dur_cap: Fraction,
    results: set[Fraction],
    allowed_durations: list[Fraction],
    prev_dur: Fraction | None,
) -> None:
    """Recursively collect all achievable sums of n notes from allowed_durations.

    Enumerates in non-increasing order (like _partition_recurse) to avoid
    counting permutations. Only records the sum, not the multiset.
    """
    if notes_left == 0:
        results.add(current_sum)
        return
    upper: Fraction = min(max_dur, km_dur_cap - current_sum)
    if prev_dur is not None:
        upper = min(upper, prev_dur)
    smallest: Fraction = allowed_durations[-1]
    for dur in allowed_durations:
        if dur > upper:
            continue
        new_sum: Fraction = current_sum + dur
        # Can remaining notes fit without exceeding cap?
        remaining_min: Fraction = smallest * (notes_left - 1)
        remaining_max: Fraction = min(dur, km_dur_cap - new_sum) * (notes_left - 1)
        if remaining_max < Fraction(0):
            continue
        if new_sum + remaining_min > km_dur_cap:
            continue
        if dur < smallest:
            break
        _collect_sums(
            notes_left=notes_left - 1,
            max_dur=max_dur,
            current_sum=new_sum,
            km_dur_cap=km_dur_cap,
            results=results,
            allowed_durations=allowed_durations,
            prev_dur=dur,
        )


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
    """Kopfmotiv orderings from a duration multiset.

    Strategies:
    - long_opening: longest note first, rest ascending (original)
    - short_opening: shortest note first, rest descending (upbeat feel)
    - palindrome: long-short-long (distinctive rhythmic cell)
    - uniform: all equal (only if multiset is uniform)
    """
    patterns: list[list[Fraction]] = []
    seen: set[tuple[Fraction, ...]] = set()

    def _add(p: list[Fraction]) -> None:
        key: tuple[Fraction, ...] = tuple(p)
        if key not in seen:
            seen.add(key)
            patterns.append(p)

    # Long-opening: longest note first, rest sorted ascending.
    longest: Fraction = max(multiset)
    remaining: list[Fraction] = list(multiset)
    remaining.remove(longest)
    _add([longest] + sorted(remaining))

    # Short-opening: shortest note first, rest sorted descending.
    shortest: Fraction = min(multiset)
    remaining2: list[Fraction] = list(multiset)
    remaining2.remove(shortest)
    _add([shortest] + sorted(remaining2, reverse=True))

    # Palindrome (long-short-long): sort ascending, place outer values
    # at edges and inner values in the middle.
    if len(multiset) >= 3:
        ascending: list[Fraction] = sorted(multiset)
        palindrome: list[Fraction] = []
        left: list[Fraction] = []
        right: list[Fraction] = []
        for i, d in enumerate(ascending):
            if i % 2 == 0:
                right.append(d)
            else:
                left.append(d)
        palindrome = list(reversed(left)) + right
        _add(palindrome)

    # Uniform: all equal — only if the multiset is actually uniform.
    if len(set(multiset)) == 1:
        _add(list(multiset))

    return patterns


def _next_distinct_permutation(seq: list[Fraction]) -> bool:
    """Advance *seq* in-place to the next distinct permutation (lexicographic).

    Returns True if a next permutation exists, False if *seq* is the last
    (fully descending).  Operates in O(n) time with no extra allocation.
    """
    n: int = len(seq)
    # Find largest i such that seq[i] < seq[i+1].
    i: int = n - 2
    while i >= 0 and seq[i] >= seq[i + 1]:
        i -= 1
    if i < 0:
        return False
    # Find largest j such that seq[i] < seq[j].
    j: int = n - 1
    while seq[j] <= seq[i]:
        j -= 1
    seq[i], seq[j] = seq[j], seq[i]
    # Reverse the suffix starting at seq[i+1].
    seq[i + 1:] = seq[i + 1:][::-1]
    return True


def _order_fortspinnung(
    multiset: list[Fraction],
    zone_onset: Fraction,
    metre: tuple[int, int],
    max_orderings: int | None = None,
) -> list[list[Fraction]]:
    """Fortspinnung orderings: distinct permutations, optionally capped.

    When max_orderings is set, groups permutations by the position of
    their longest note and picks one representative per position.
    This ensures the output contains orderings with the longest note
    at the start, middle, and end — not always in one place.

    Uses a next-permutation algorithm to iterate distinct permutations
    in O(n) per step, avoiding the factorial blowup of itertools.permutations.
    """
    longest: Fraction = max(multiset)
    # Start from the lexicographically smallest permutation.
    perm: list[Fraction] = sorted(multiset)

    if max_orderings is None:
        # Uncapped: collect all distinct permutations.
        all_perms: list[list[Fraction]] = [list(perm)]
        while _next_distinct_permutation(perm):
            all_perms.append(list(perm))
        return all_perms

    # Capped: directly construct one ordering per target position.
    # Place the longest note at evenly-spaced positions across the zone,
    # fill the rest sorted ascending.  O(max_orderings * n log n).
    n: int = len(multiset)
    rest: list[Fraction] = sorted(multiset)
    rest.remove(longest)
    # Choose target positions spread across [0, n-1].
    if max_orderings >= n:
        targets: list[int] = list(range(n))
    elif max_orderings == 1:
        targets = [0]
    else:
        targets = sorted(set(
            round(i * (n - 1) / (max_orderings - 1))
            for i in range(max_orderings)
        ))
    result: list[list[Fraction]] = []
    for pos in targets:
        ordering: list[Fraction] = list(rest)
        ordering.insert(pos, longest)
        result.append(ordering)
    return result


def _partition_zone(
    zone_duration: Fraction,
    n_notes: int,
    max_duration: Fraction = max(VALID_DURATIONS),
    min_duration: Fraction = Fraction(1, 32),
) -> list[list[Fraction]]:
    """Return all multisets of n_notes valid durations summing to zone_duration.

    Each multiset is returned sorted in non-increasing order (canonical form).
    """
    assert n_notes >= 1
    assert zone_duration > Fraction(0)
    allowed: list[Fraction] = [d for d in _SORTED_DURATIONS if d >= min_duration]
    assert len(allowed) > 0, (
        f"No valid durations >= {min_duration}"
    )
    results: list[list[Fraction]] = []
    _partition_recurse(
        remaining=zone_duration,
        notes_left=n_notes,
        max_dur=max_duration,
        current=[],
        results=results,
        allowed_durations=allowed,
    )
    return results


def _partition_recurse(
    remaining: Fraction,
    notes_left: int,
    max_dur: Fraction,
    current: list[Fraction],
    results: list[list[Fraction]],
    allowed_durations: list[Fraction],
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
    smallest: Fraction = allowed_durations[-1]
    lower: Fraction = remaining - (notes_left - 1) * upper
    if lower < smallest:
        lower = smallest
    for dur in allowed_durations:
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
            allowed_durations=allowed_durations,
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


def enumerate_km_rhythm_patterns(
    total_dur: Fraction,
    length_bars: int,
    bl: Fraction,
    rhythmic_archetype: str = "running",
    min_duration: Fraction = Fraction(1, 8),
) -> list[list[Fraction]]:
    """Enumerate kopfmotiv rhythm patterns across all valid note counts and durations.

    Curated templates (from km_rhythm_templates.yaml, keyed by
    rhythmic_archetype) are prepended to the result so they are tried
    first.  The existing multiset enumeration follows, adding any
    additional valid patterns not already covered.

    Zone duration constraints: dur(fort) >= dur(km) >= dur(kad), and every
    zone >= 1/3 bar. This gives km_dur_cap = (total - min_zone) / 2.
    """
    km_min: int = KM_MIN_NOTES
    km_max: int = length_bars + KM_MAX_NOTES_OFFSET

    min_zone: Fraction = bl / 3
    km_dur_cap: Fraction = (total_dur - min_zone) / 2
    assert km_dur_cap >= min_zone, (
        f"Subject too short for 3 zones: total_dur={total_dur}, "
        f"min_zone={min_zone}, km_dur_cap={km_dur_cap}"
    )

    seen: set[tuple[Fraction, ...]] = set()
    result: list[list[Fraction]] = []

    # Phase A: curated templates from YAML (priority placement).
    templates: dict[str, list[list[Fraction]]] = _load_km_templates()
    curated: list[list[Fraction]] = templates.get(rhythmic_archetype, [])
    for pat in curated:
        pat_dur: Fraction = sum(pat, Fraction(0))
        if pat_dur < min_zone or pat_dur > km_dur_cap:
            continue
        n_notes: int = len(pat)
        if n_notes < km_min or n_notes > km_max:
            continue
        if any(d < min_duration for d in pat):
            continue
        key: tuple[Fraction, ...] = tuple(pat)
        if key not in seen:
            seen.add(key)
            result.append(pat)

    _logger.debug(
        "km curated templates for %s: %d accepted", rhythmic_archetype, len(result),
    )

    # Phase B: exhaustive multiset enumeration (existing logic).
    allowed: list[Fraction] = [d for d in _SORTED_DURATIONS if d >= min_duration]

    for n in range(km_min, km_max + 1):
        km_dur_set: set[Fraction] = set()
        _collect_sums(
            notes_left=n,
            max_dur=max(VALID_DURATIONS),
            current_sum=Fraction(0),
            km_dur_cap=km_dur_cap,
            results=km_dur_set,
            allowed_durations=allowed,
            prev_dur=None,
        )
        for km_dur in sorted(km_dur_set):
            if km_dur < min_zone:
                continue
            patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
                zone_duration=km_dur,
                metre=(4, 4),
                zone_onset=Fraction(0),
                zone="kopfmotiv",
                bl=bl,
                min_duration=min_duration,
                note_count_range=(n, n),
            )
            for p in patterns:
                key = tuple(p)
                if key not in seen:
                    seen.add(key)
                    result.append(p)

    return result


def enumerate_rhythm_patterns(
    zone_duration: Fraction,
    metre: tuple[int, int],
    zone_onset: Fraction,
    zone: str,
    bl: Fraction,
    notes_per_bar: tuple[int, int] | None = None,
    min_duration: Fraction = Fraction(1, 32),
    max_orderings: int | None = None,
    note_count_range: tuple[int, int] | None = None,
    filter_duration_runs: bool = True,
) -> list[list[Fraction]]:
    """Enumerate all valid rhythm patterns for a zone via duration partitioning.

    Returns a list of patterns, where each pattern is a list of Fraction
    durations summing exactly to zone_duration.

    Note count is derived from notes_per_bar and zone_duration unless
    note_count_range is provided (used by the kopfmotiv wrapper to set
    the count directly).
    """
    assert zone_duration > Fraction(0), (
        f"zone_duration must be positive, got {zone_duration}"
    )
    if note_count_range is not None:
        n_min, n_max = note_count_range
    else:
        assert notes_per_bar is not None, (
            "notes_per_bar required when note_count_range is not provided"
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
            min_duration=min_duration,
        )
        # Sort by rhythmic balance: lower max/min ratio first (more even
        # durations), tie-break by distinct value count descending (more
        # variety preferred).  This prevents minim-heavy multisets from
        # always winning tie-breaks in the diversity selection.
        multisets.sort(key=lambda ms: (
            max(ms) / min(ms),
            -len(set(ms)),
        ))
        for ms in multisets:
            if zone == "kopfmotiv":
                # Reject uniform multisets: kopfmotiv must have rhythmic variety.
                if len(set(ms)) < 2:
                    continue
                orderings: list[list[Fraction]] = _order_kopfmotiv(multiset=ms)
            elif zone == "kadenz":
                # Kadenz sorts ascending — last note is max(ms).
                # Reject multisets whose longest note < MIN_CLOSING_DURATION.
                if max(ms) < MIN_CLOSING_DURATION:
                    continue
                orderings = [_order_kadenz(multiset=ms)]
            else:
                orderings = _order_fortspinnung(
                    multiset=ms,
                    zone_onset=zone_onset,
                    metre=metre,
                    max_orderings=max_orderings,
                )
            for pattern in orderings:
                key: tuple[Fraction, ...] = tuple(pattern)
                if key in seen:
                    continue
                if not _check_grid_alignment(
                    pattern=pattern,
                    zone_onset=zone_onset,
                    bl=bl,
                ):
                    continue
                if filter_duration_runs and _has_duration_run(pattern=pattern):
                    continue
                seen.add(key)
                assert sum(pattern) == zone_duration
                for dur in pattern:
                    assert dur in VALID_DURATIONS, (
                        f"Duration {dur} not in VALID_DURATIONS"
                    )
                result.append(pattern)
    return result
