"""Public rhythm-pattern enumeration for the subject generator: the zone
realiser (enumerate_rhythm_patterns) plus beat classification and CS
rhythmic-complementarity scoring. The former rhythm_enum.py's public API lands
here; the private machinery lives in the sibling theory.rhythm_{partition,shape,
order,km_templates} modules. enumerate_rhythm_patterns's inner loops are factored
into _orderings_for_zone / _accept_patterns so every function stays <=30
statements (behaviour identical)."""

from fractions import Fraction

from theory.metre import is_strong_beat_onset
from theory.sg_constants import MIN_CLOSING_DURATION, VALID_DURATIONS
from theory.rhythm_partition import _partition_zone
from theory.rhythm_shape import (
    _check_grid_alignment,
    _derive_zone_note_counts,
    _has_duration_run,
)
from theory.rhythm_order import (
    _order_fortspinnung,
    _order_kadenz,
    _order_kopfmotiv,
)

__all__ = [
    "classify_beats",
    "enumerate_rhythm_patterns",
    "score_rhythmic_complementarity",
]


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


def _orderings_for_zone(
    ms: list[Fraction],
    zone: str,
    zone_onset: Fraction,
    metre: tuple[int, int],
    max_orderings: int | None,
) -> list[list[Fraction]]:
    """The zone-specific orderings of one duration multiset. Returns [] when the
    multiset is rejected for the zone: a uniform kopfmotiv (no rhythmic variety),
    or a kadenz whose longest note is below MIN_CLOSING_DURATION."""
    if zone == "kopfmotiv":
        # Reject uniform multisets: kopfmotiv must have rhythmic variety.
        if len(set(ms)) < 2:
            return []
        return _order_kopfmotiv(multiset=ms)
    if zone == "kadenz":
        # Kadenz sorts ascending -- last note is max(ms). Reject multisets whose
        # longest note < MIN_CLOSING_DURATION.
        if max(ms) < MIN_CLOSING_DURATION:
            return []
        return [_order_kadenz(multiset=ms)]
    return _order_fortspinnung(
        multiset=ms,
        zone_onset=zone_onset,
        metre=metre,
        max_orderings=max_orderings,
    )


def _accept_patterns(
    orderings: list[list[Fraction]],
    zone_onset: Fraction,
    bl: Fraction,
    zone_duration: Fraction,
    filter_duration_runs: bool,
    seen: set[tuple[Fraction, ...]],
    result: list[list[Fraction]],
) -> None:
    """Grid-align + duration-run filter each ordering; the survivors (deduped via
    *seen*) are appended to *result*. Mutates seen/result in place."""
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
    min_notes: int = 1,
) -> list[list[Fraction]]:
    """Enumerate all valid rhythm patterns for a zone via duration partitioning.

    Returns a list of patterns, where each pattern is a list of Fraction
    durations summing exactly to zone_duration.

    Note count is derived from notes_per_bar and zone_duration unless
    note_count_range is provided (used by the kopfmotiv wrapper to set
    the count directly). `min_notes` raises the derived floor for a zone whose
    architecture demands one (#0199); it does not apply to the note_count_range
    branch, which states its count outright.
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
            min_notes=min_notes,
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
            orderings: list[list[Fraction]] = _orderings_for_zone(
                ms=ms,
                zone=zone,
                zone_onset=zone_onset,
                metre=metre,
                max_orderings=max_orderings,
            )
            if not orderings:
                continue
            _accept_patterns(
                orderings=orderings,
                zone_onset=zone_onset,
                bl=bl,
                zone_duration=zone_duration,
                filter_duration_runs=filter_duration_runs,
                seen=seen,
                result=result,
            )
    return result
