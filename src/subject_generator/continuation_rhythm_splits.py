"""Phase 3 helpers: fort/kad duration-split enumeration and interval extraction."""

from fractions import Fraction

from theory.sg_constants import MIN_ZONE_BAR_FRACTION


def _enumerate_fort_kad_splits(
    remainder: Fraction,
    km_dur: Fraction,
    bl: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """Enumerate valid (fort_dur, kad_dur) splits for the remainder after km.

    Constraints: dur(fort) >= dur(km) >= dur(kad), all zones >= 1/3 bar.
    Steps on a 1/8 grid so that all zone durations are achievable sums of
    VALID_DURATIONS.
    """
    min_zone: Fraction = bl * MIN_ZONE_BAR_FRACTION
    fort_floor: Fraction = max(km_dur, min_zone)

    step: Fraction = Fraction(1, 8)
    splits: list[tuple[Fraction, Fraction]] = []

    kad: Fraction = step
    while kad <= km_dur:
        if kad >= min_zone:
            fort: Fraction = remainder - kad
            if fort >= fort_floor:
                splits.append((fort, kad))
        kad += step

    return splits


def _extract_km_intervals(
    degrees: tuple[int, ...],
) -> tuple[int, ...]:
    """Extract the interval pattern from a Kopfmotiv degree sequence."""
    raw: list[int] = [d2 - d1 for d1, d2 in zip(degrees, degrees[1:])]
    return tuple(
        s - 7 if s > 3 else s + 7 if s < -3 else s for s in raw
    )


def _semitones_to_diatonic_leap(
    max_leap_semitones: int,
) -> int:
    """Approximate conversion from semitone leap limit to diatonic steps."""
    if max_leap_semitones <= 2:
        return 1
    if max_leap_semitones <= 4:
        return 2
    if max_leap_semitones <= 5:
        return 3
    if max_leap_semitones <= 7:
        return 4
    if max_leap_semitones <= 9:
        return 5
    return 6
