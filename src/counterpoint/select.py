"""The selection layer: rank the legal library by taste (design S2 commitment 3).

Everything the old solver enforced as a HARD melodic constraint (contour, span/descent
caps, stepwise/tonic economy, the characteristic leap) is a PREFERENCE, not a
subject-legality law, so it lives here as a SCORE that reorders the legal set -- it may
reorder a legal pair, never remove one. `enumerate` returns the least-varied solutions
first, so without this the library surfaces static subjects that are perfectly legal and
perfectly dull.

ADAPTED (not copied) from the old subject_generator kopfmotiv scorer
(objective_kopfmotiv_score._score_melodic_quality). The proven wheat-from-chaff signal is
the HEAD's shape -- the kopfmotiv is the motif that gives a subject its identity -- read on
PITCH LEVELS (the unwrapped cumulative line), NOT degrees: degrees wrap
(((d-1+iv) % 7)+1), which folds a seventh onto a second and reads a falling fifth as
rising, so they cannot answer a shape question. We start by scoring just the kopfmotiv;
tail shape and rhythm are later refinements.
"""

# Largest diatonic leap normalised so a fourth (3 steps) reads as a full characteristic
# leap -- the old _max_leap_norm denominator, unchanged.
_LEAP_FULL_STEPS: int = 3


def kopfmotiv_interest(head_levels: list[int], contour: str = "mixed") -> float:
    """Memorability of a subject's head in [0,1] -- the equal-weight mean of four
    adapted shape components on the head's pitch levels. Higher = a head that varies its
    intervals, changes direction, carries a characteristic leap, and matches the affect
    contour."""
    n: int = len(head_levels)
    if n < 2:
        return 0.0
    variety: float = _interval_variety(head_levels, n)
    change: float = _contour_change_ratio(head_levels, n)
    leap: float = _max_leap_norm(head_levels, n)
    align: float = _contour_alignment(contour, head_levels, n)
    return (variety + change + leap + align) / 4.0


def _interval_variety(levels: list[int], n: int) -> float:
    """Distinct absolute interval sizes / (n-1) -- a static or one-interval head scores low."""
    return len({abs(levels[i + 1] - levels[i]) for i in range(n - 1)}) / (n - 1)


def _contour_change_ratio(levels: list[int], n: int) -> float:
    """Direction reversals / max possible -- a monotone or flat head scores low."""
    signs: list[int] = [
        (levels[i] > levels[i - 1]) - (levels[i] < levels[i - 1]) for i in range(1, n)
    ]
    nonzero: list[int] = [s for s in signs if s != 0]
    changes: int = sum(1 for i in range(1, len(nonzero)) if nonzero[i] != nonzero[i - 1])
    return changes / max(1, len(signs) - 1)


def _max_leap_norm(levels: list[int], n: int) -> float:
    """Largest raw leap normalised so a fourth = 1.0 -- rewards a characteristic leap."""
    widest: int = max(abs(levels[i + 1] - levels[i]) for i in range(n - 1))
    return min(1.0, widest / _LEAP_FULL_STEPS)


def _contour_alignment(contour: str, levels: list[int], n: int) -> float:
    """Soft match of the head against the intended affect contour."""
    if contour == "arch":
        peak: bool = n >= 3 and any(
            levels[i] > levels[0] and levels[i] > levels[-1] for i in range(1, n - 1)
        )
        return 1.0 if peak else 0.3
    if contour == "ascending":
        return 1.0 if levels[-1] > levels[0] else 0.3
    if contour == "descending":
        return 1.0 if levels[-1] < levels[0] else 0.3
    return 0.5
