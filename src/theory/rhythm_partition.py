"""Constrained duration-partition enumeration: all multisets of N valid
durations summing to a zone duration, in canonical non-increasing order. Split
out of the former rhythm_enum.py toward the M008 <=80-SLOC aim."""

from fractions import Fraction

from theory.sg_constants import VALID_DURATIONS

# Durations sorted descending for partition enumeration.
_SORTED_DURATIONS: list[Fraction] = sorted(VALID_DURATIONS, reverse=True)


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
