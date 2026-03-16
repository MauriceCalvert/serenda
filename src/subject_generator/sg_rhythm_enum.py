"""Rhythm pattern enumeration for the subject generator pipeline."""

from fractions import Fraction

from src.subject_generator.sg_constants import (
    DENSITY_BASE_DURATION,
    LONGER_2,
    LONGER_DURATION,
    VALID_DURATIONS,
)
from src.subject_generator.sg_metre import (
    bar_length,
    is_strong_beat_onset,
)


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _barlines_in_zone(
    zone_onset: Fraction,
    zone_duration: Fraction,
    metre: tuple[int, int],
) -> list[Fraction]:
    """Return barline positions strictly inside (zone_onset, zone_onset + zone_duration)."""
    bl: Fraction = bar_length(metre=metre)
    first_bar: int = int(zone_onset / bl)
    if zone_onset > bl * first_bar:
        first_bar += 1
    zone_end: Fraction = zone_onset + zone_duration
    result: list[Fraction] = []
    bar: int = first_bar
    while True:
        pos: Fraction = bl * bar
        if pos >= zone_end:
            break
        if pos > zone_onset:
            result.append(pos)
        bar += 1
    return result


def _enumerate_cadential(
    zone_duration: Fraction,
    density: str,
) -> list[list[Fraction]]:
    """Enumerate cadential broadening pattern for the Kadenz zone."""
    base: Fraction = DENSITY_BASE_DURATION[density]
    penult: Fraction = LONGER_DURATION.get(base, base)
    final: Fraction = LONGER_2.get(base, penult)
    if final not in VALID_DURATIONS:
        final = penult

    body_dur: Fraction = zone_duration - penult - final
    if body_dur < Fraction(0):
        return _enumerate_running(zone_duration=zone_duration, density=density)

    n_body: int = int(body_dur / base)
    body_leftover: Fraction = body_dur - n_body * base
    pattern: list[Fraction] = [base] * n_body
    if body_leftover > Fraction(0):
        if body_leftover not in VALID_DURATIONS:
            return _enumerate_running(zone_duration=zone_duration, density=density)
        pattern.append(body_leftover)
    pattern.append(penult)
    pattern.append(final)

    assert sum(pattern) == zone_duration
    for d in pattern:
        assert d in VALID_DURATIONS, f"Cadential duration {d} not in VALID_DURATIONS"
    return [pattern]


def _enumerate_dotted(
    zone_duration: Fraction,
    density: str,
    metre: tuple[int, int],
) -> list[list[Fraction]]:
    """Enumerate dotted long-short pair patterns filling zone_duration."""
    base: Fraction = DENSITY_BASE_DURATION[density]
    long_val: Fraction = base * Fraction(3, 2)
    short_val: Fraction = base * Fraction(1, 2)
    pair_sum: Fraction = long_val + short_val
    assert long_val in VALID_DURATIONS, (
        f"Dotted long value {long_val} not in VALID_DURATIONS; "
        f"density={density!r}, base={base}"
    )
    assert short_val in VALID_DURATIONS, (
        f"Dotted short value {short_val} not in VALID_DURATIONS; "
        f"density={density!r}, base={base}"
    )
    n_complete_pairs: int = int(zone_duration / pair_sum)
    remainder: Fraction = zone_duration - n_complete_pairs * pair_sum
    pattern: list[Fraction] = []
    for _ in range(n_complete_pairs):
        pattern.append(long_val)
        pattern.append(short_val)
    if remainder > Fraction(0):
        assert remainder in VALID_DURATIONS, (
            f"Dotted remainder {remainder} not in VALID_DURATIONS; "
            f"zone_duration={zone_duration}, pair_sum={pair_sum}"
        )
        pattern.append(remainder)
    assert sum(pattern) == zone_duration
    return [pattern]


def _enumerate_kopfmotiv(
    zone_duration: Fraction,
    density: str,
) -> list[list[Fraction]]:
    """Enumerate Kopfmotiv patterns: long-opening + uniform."""
    base: Fraction = DENSITY_BASE_DURATION[density]
    long: Fraction | None = LONGER_DURATION.get(base)
    patterns: list[list[Fraction]] = []

    # Pattern 1: long-opening.
    if long is not None and long <= zone_duration and long in VALID_DURATIONS:
        remainder: Fraction = zone_duration - long
        n_tail: int = int(remainder / base)
        tail_leftover: Fraction = remainder - n_tail * base
        pattern: list[Fraction] = [long] + [base] * n_tail
        if tail_leftover > Fraction(0):
            assert tail_leftover in VALID_DURATIONS, (
                f"Kopfmotiv tail leftover {tail_leftover} not in VALID_DURATIONS"
            )
            pattern.append(tail_leftover)
        assert sum(pattern) == zone_duration
        patterns.append(pattern)

    # Pattern 2: uniform (always).
    patterns.extend(_enumerate_running(zone_duration=zone_duration, density=density))

    return patterns


def _enumerate_mixed(
    zone_duration: Fraction,
    zone_onset: Fraction,
    density: str,
    metre: tuple[int, int],
) -> list[list[Fraction]]:
    """Enumerate mixed running/suspensive bar assignments."""
    bl: Fraction = bar_length(metre=metre)
    base: Fraction = DENSITY_BASE_DURATION[density]
    n_bars: int = int(zone_duration / bl)
    bar_remainder: Fraction = zone_duration - n_bars * bl
    if bar_remainder > Fraction(0):
        n_bars += 1
    if n_bars <= 1:
        return _enumerate_running(
            zone_duration=zone_duration,
            density=density,
        )

    results: list[list[Fraction]] = []
    for mask in range(1, 2 ** (n_bars - 1)):
        pattern: list[Fraction] = []
        valid: bool = True

        for bar_idx in range(n_bars):
            this_bar_dur: Fraction = min(bl, zone_duration - bl * bar_idx)
            if bar_remainder > Fraction(0) and bar_idx == n_bars - 1:
                this_bar_dur = bar_remainder

            is_suspensive: bool = (
                bar_idx > 0 and (mask >> (bar_idx - 1)) & 1 == 1
            )

            if is_suspensive:
                assert len(pattern) > 0
                prev_dur: Fraction = pattern[-1]
                tied_dur: Fraction = prev_dur + base
                if tied_dur not in VALID_DURATIONS:
                    valid = False
                    break
                pattern[-1] = tied_dur
                remaining: Fraction = this_bar_dur - base
                n_notes: int = int(remaining / base)
                leftover: Fraction = remaining - n_notes * base
                pattern.extend([base] * n_notes)
                if leftover > Fraction(0):
                    if leftover not in VALID_DURATIONS:
                        valid = False
                        break
                    pattern.append(leftover)
            else:
                n_notes = int(this_bar_dur / base)
                leftover = this_bar_dur - n_notes * base
                pattern.extend([base] * n_notes)
                if leftover > Fraction(0):
                    if leftover not in VALID_DURATIONS:
                        valid = False
                        break
                    pattern.append(leftover)

        if not valid:
            continue
        assert sum(pattern) == zone_duration, (
            f"Mixed pattern sum {sum(pattern)} != zone_duration {zone_duration}"
        )
        for dur in pattern:
            assert dur in VALID_DURATIONS, (
                f"Mixed pattern has invalid duration {dur}"
            )
        results.append(pattern)

    return results


def _enumerate_running(
    zone_duration: Fraction,
    density: str,
) -> list[list[Fraction]]:
    """Single pattern of equal-value notes at the density base duration."""
    base: Fraction = DENSITY_BASE_DURATION[density]
    n_full: int = int(zone_duration / base)
    remainder: Fraction = zone_duration - n_full * base
    pattern: list[Fraction] = [base] * n_full
    if remainder > Fraction(0):
        assert remainder in VALID_DURATIONS, (
            f"Running remainder {remainder} not in VALID_DURATIONS; "
            f"zone_duration={zone_duration}, base={base}"
        )
        pattern.append(remainder)
    assert sum(pattern) == zone_duration
    return [pattern]


def _enumerate_running_with_pillars(
    zone_duration: Fraction,
    zone_onset: Fraction,
    density: str,
    metre: tuple[int, int],
) -> list[list[Fraction]]:
    """Uniform pattern plus pillar variants for Fortspinnung."""
    base: Fraction = DENSITY_BASE_DURATION[density]
    long: Fraction | None = LONGER_DURATION.get(base)
    patterns: list[list[Fraction]] = list(
        _enumerate_running(zone_duration=zone_duration, density=density)
    )

    if long is None or long not in VALID_DURATIONS:
        return patterns

    # Build the uniform onset list to find strong-beat positions.
    n_full: int = int(zone_duration / base)
    onsets: list[Fraction] = [zone_onset + base * i for i in range(n_full)]

    # Single-pillar variants.
    for i, onset in enumerate(onsets):
        if i == 0:
            continue  # don't pillar the very first note (kopfmotiv territory)
        if i + 1 >= n_full:
            continue  # need a following note to absorb
        if not is_strong_beat_onset(onset=onset, metre=metre):
            continue
        # Replace notes at i and i+1 with one long note.
        variant: list[Fraction] = [base] * i + [long] + [base] * (n_full - i - 2)
        # Handle remainder if zone_duration wasn't evenly divisible.
        remainder: Fraction = zone_duration - sum(variant)
        if remainder > Fraction(0):
            if remainder not in VALID_DURATIONS:
                continue
            variant.append(remainder)
        elif remainder < Fraction(0):
            continue
        if sum(variant) != zone_duration:
            continue
        if all(d in VALID_DURATIONS for d in variant):
            patterns.append(variant)

    return patterns


def _enumerate_suspensive(
    zone_duration: Fraction,
    zone_onset: Fraction,
    density: str,
    metre: tuple[int, int],
) -> list[list[Fraction]]:
    """Enumerate suspensive patterns with barline-crossing ties."""
    base: Fraction = DENSITY_BASE_DURATION[density]
    barlines: list[Fraction] = _barlines_in_zone(
        zone_onset=zone_onset,
        zone_duration=zone_duration,
        metre=metre,
    )
    if not barlines:
        return []

    n_full: int = int(zone_duration / base)
    leftover: Fraction = zone_duration - n_full * base

    results: list[list[Fraction]] = []

    for barline in barlines:
        offset_from_start: Fraction = barline - zone_onset
        k_frac: Fraction = offset_from_start / base
        if k_frac != int(k_frac):
            continue
        k: int = int(k_frac) - 1
        if k < 0 or k + 1 >= n_full:
            continue
        tied_dur: Fraction = base * 2
        if tied_dur not in VALID_DURATIONS:
            continue

        pattern: list[Fraction] = []
        for i in range(n_full):
            if i == k:
                pattern.append(tied_dur)
            elif i == k + 1:
                continue
            else:
                pattern.append(base)
        if leftover > Fraction(0):
            assert leftover in VALID_DURATIONS, (
                f"Suspensive leftover {leftover} not in VALID_DURATIONS"
            )
            pattern.append(leftover)

        assert sum(pattern) == zone_duration, (
            f"Suspensive pattern sum {sum(pattern)} != {zone_duration}"
        )
        results.append(pattern)

    return results


def _zone_has_internal_strong_beats(
    zone_onset: Fraction,
    zone_duration: Fraction,
    metre: tuple[int, int],
) -> bool:
    """True if the zone contains any strong beat position strictly after zone_onset."""
    bl: Fraction = bar_length(metre=metre)
    beat_unit: Fraction = Fraction(1, metre[1])
    strong_step: Fraction = beat_unit * 2
    zone_end: Fraction = zone_onset + zone_duration
    first_bar: int = int(zone_onset / bl)
    last_bar: int = int((zone_end - Fraction(1, 10 ** 9)) / bl) if zone_end > Fraction(0) else 0
    for bar in range(first_bar, last_bar + 1):
        bar_onset: Fraction = bl * bar
        beat: Fraction = Fraction(0)
        while beat < bl:
            t: Fraction = bar_onset + beat
            if zone_onset < t < zone_end:
                if is_strong_beat_onset(onset=t, metre=metre):
                    return True
            beat += strong_step
    return False


# ---------------------------------------------------------------------------
# Public API (alphabetical)
# ---------------------------------------------------------------------------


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
    archetype: str,
    density: str,
    metre: tuple[int, int],
    zone_onset: Fraction = Fraction(0),
    zone: str = "fortspinnung",
) -> list[list[Fraction]]:
    """Enumerate all valid rhythm patterns for a zone.

    Returns a list of patterns, where each pattern is a list of Fraction
    durations summing exactly to zone_duration.
    """
    assert zone_duration > Fraction(0), (
        f"zone_duration must be positive, got {zone_duration}"
    )
    assert density in DENSITY_BASE_DURATION, (
        f"Unknown density {density!r}; expected one of {sorted(DENSITY_BASE_DURATION)}"
    )

    if zone == "kopfmotiv":
        raw: list[list[Fraction]] = _enumerate_kopfmotiv(
            zone_duration=zone_duration,
            density=density,
        )
    elif zone == "kadenz":
        raw = _enumerate_cadential(
            zone_duration=zone_duration,
            density=density,
        )
    elif archetype == "running":
        raw = _enumerate_running_with_pillars(
            zone_duration=zone_duration,
            zone_onset=zone_onset,
            density=density,
            metre=metre,
        )
    elif archetype == "dotted":
        raw = _enumerate_dotted(
            zone_duration=zone_duration,
            density=density,
            metre=metre,
        )
    elif archetype == "suspensive":
        raw = _enumerate_suspensive(
            zone_duration=zone_duration,
            zone_onset=zone_onset,
            density=density,
            metre=metre,
        )
    elif archetype == "mixed":
        raw = _enumerate_mixed(
            zone_duration=zone_duration,
            zone_onset=zone_onset,
            density=density,
            metre=metre,
        )
    else:
        assert False, (
            f"Unknown archetype {archetype!r}; "
            f"expected running|dotted|suspensive|mixed"
        )

    # Strong-beat filter: at least one note onset on an internal strong beat.
    # Waived for kopfmotiv/kadenz (zone-specific enumeration handles rhythm),
    # when the zone contains no internal strong beats (e.g. half-bar zones),
    # or for suspensive/mixed archetypes where the idiom intentionally ties
    # across strong beats.
    apply_strong_filter: bool = (
        zone == "fortspinnung"
        and archetype in ("running", "dotted")
        and _zone_has_internal_strong_beats(
            zone_onset=zone_onset,
            zone_duration=zone_duration,
            metre=metre,
        )
    )

    result: list[list[Fraction]] = []
    for pattern in raw:
        assert sum(pattern) == zone_duration
        for dur in pattern:
            assert dur in VALID_DURATIONS, (
                f"Duration {dur} not in VALID_DURATIONS"
            )
        if apply_strong_filter:
            has_internal: bool = False
            onset: Fraction = zone_onset
            for i, dur in enumerate(pattern):
                if i > 0 and is_strong_beat_onset(onset=onset, metre=metre):
                    has_internal = True
                    break
                onset += dur
            if not has_internal:
                continue
        result.append(pattern)

    return result
