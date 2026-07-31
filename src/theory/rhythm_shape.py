"""Rhythm grid/shape helpers: duration runs, undotting, grid alignment, and the
per-zone note-count derivation. Leaf helpers of the rhythm-pattern enumerator
(theory.rhythm_enumerate), split out of the former rhythm_enum.py toward the
M008 <=80-SLOC aim."""

from fractions import Fraction
from math import ceil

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


def _derive_zone_note_counts(
    zone_duration: Fraction,
    notes_per_bar: tuple[int, int],
    bl: Fraction,
    *,
    min_notes: int = 1,
) -> tuple[int, int]:
    """Derive (min_notes, max_notes) for a zone from the per-bar target.

    `min_notes` is the zone's own architectural floor -- the Fortspinnung needs at least
    FORT_MIN_NOTES and the Kadenz at least KAD_MIN_NOTES (#0199). It is passed EXPLICITLY
    rather than keyed off the `zone` string, and that is load-bearing: four non-subject
    callers (gait_renderer_rhythm x2, ground_bass_walk, rhythm_budget) pass
    `zone="fortspinnung"` purely as an ORDERING mode, so a string-keyed floor would silently
    forbid 1- and 2-note gait, ground-bass and countersubject rhythms.

    `n_max` below is already `max(n_min, ...)`, so lifting the floor lifts the ceiling with
    it and `range(n_min, n_max + 1)` can never invert.
    """
    assert min_notes >= 1, f"min_notes must be >= 1, got {min_notes}"
    ratio: float = float(zone_duration / bl)
    n_min: int = max(min_notes, round(notes_per_bar[0] * ratio))
    n_max: int = max(n_min, ceil(notes_per_bar[1] * ratio))
    return (n_min, n_max)
