"""Tests for sg_rhythm_enum: partition-based rhythm pattern enumeration."""

from fractions import Fraction

import pytest

from theory.sg_constants import VALID_DURATIONS
from theory.rhythm_enumerate import (
    classify_beats,
    enumerate_rhythm_patterns,
    score_rhythmic_complementarity,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

METRE_4_4: tuple[int, int] = (4, 4)
BL_4_4: Fraction = Fraction(1)
# Zone note-count windows, stated outright. They were per-BAR bands (`notes_per_bar`)
# until #0440 retired that field and the derivation under it; the enumerator now takes
# the zone's own (min, max) count, which is what gait.gait_rhythm always passed.
COUNT_MODERATE: tuple[int, int] = (3, 5)
COUNT_FEW: tuple[int, int] = (2, 3)
COUNT_MANY: tuple[int, int] = (5, 7)


# ---------------------------------------------------------------------------
# Partition-based enumeration tests
# ---------------------------------------------------------------------------


def check_patterns_sum_to_zone_duration() -> None:
    """Every returned pattern sums exactly to zone_duration."""
    cases: list[tuple[Fraction, str, tuple[int, int]]] = [
        (Fraction(1, 2), "kopfmotiv", COUNT_MODERATE),
        (Fraction(1, 2), "fortspinnung", COUNT_MODERATE),
        (Fraction(1), "kadenz", COUNT_MODERATE),
        (Fraction(1), "fortspinnung", COUNT_MANY),
        (Fraction(3, 4), "fortspinnung", COUNT_FEW),
    ]
    for zone_dur, zone, window in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            metre=METRE_4_4,
            zone_onset=Fraction(0),
            zone=zone,
            note_count_range=window,
            bl=BL_4_4,
        )
        for pattern in patterns:
            assert sum(pattern) == zone_dur, (
                f"Pattern sum {sum(pattern)} != {zone_dur} for {zone}/{window}"
            )


def check_all_durations_valid() -> None:
    """Every duration in every returned pattern is in VALID_DURATIONS."""
    cases: list[tuple[Fraction, str, tuple[int, int]]] = [
        (Fraction(1, 2), "kopfmotiv", COUNT_MODERATE),
        (Fraction(1, 2), "fortspinnung", COUNT_MODERATE),
        (Fraction(1), "kadenz", COUNT_MODERATE),
        (Fraction(1), "fortspinnung", COUNT_MANY),
    ]
    for zone_dur, zone, window in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            metre=METRE_4_4,
            zone_onset=Fraction(0),
            zone=zone,
            note_count_range=window,
            bl=BL_4_4,
        )
        for pattern in patterns:
            for dur in pattern:
                assert dur in VALID_DURATIONS, (
                    f"Invalid duration {dur} in {zone}/{window} pattern"
                )


def check_no_duplicate_patterns() -> None:
    """No two patterns in the same enumeration are identical."""
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        note_count_range=COUNT_MODERATE,
        bl=BL_4_4,
    )
    keys: list[tuple[Fraction, ...]] = [tuple(p) for p in patterns]
    assert len(keys) == len(set(keys)), "Duplicate patterns found"


def check_kopfmotiv_moderate_half_bar() -> None:
    """Kopfmotiv moderate half-bar 4/4: produces multiple patterns with varied note counts."""
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="kopfmotiv",
        note_count_range=COUNT_MODERATE,
        bl=BL_4_4,
    )
    assert len(patterns) >= 2, f"Expected >=2 kopfmotiv patterns, got {len(patterns)}"
    note_counts: set[int] = {len(p) for p in patterns}
    assert len(note_counts) >= 2, (
        f"Expected at least 2 different note counts, got {note_counts}"
    )


def check_kopfmotiv_orderings_are_strategies() -> None:
    """Each kopfmotiv pattern is one of the as-built ordering strategies:
    long-opening (longest first, rest ascending), short-opening
    (shortest first, rest descending), or palindrome. Uniform multisets
    are rejected for the kopfmotiv zone (rhythmic variety required)."""
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="kopfmotiv",
        note_count_range=COUNT_MODERATE,
        bl=BL_4_4,
    )
    assert len(patterns) >= 1
    for pattern in patterns:
        ms: list[Fraction] = sorted(pattern)
        assert len(set(ms)) > 1, f"Uniform kopfmotiv pattern leaked: {pattern}"

        longest: Fraction = max(ms)
        rest_long: list[Fraction] = list(ms)
        rest_long.remove(longest)
        long_opening: list[Fraction] = [longest] + sorted(rest_long)

        shortest: Fraction = min(ms)
        rest_short: list[Fraction] = list(ms)
        rest_short.remove(shortest)
        short_opening: list[Fraction] = [shortest] + sorted(rest_short, reverse=True)

        left: list[Fraction] = []
        right: list[Fraction] = []
        for i, d in enumerate(ms):
            if i % 2 == 0:
                right.append(d)
            else:
                left.append(d)
        palindrome: list[Fraction] = list(reversed(left)) + right

        assert pattern in (long_opening, short_opening, palindrome), (
            f"Pattern {pattern} matches no kopfmotiv ordering strategy"
        )


def check_kadenz_broadening() -> None:
    """Kadenz patterns have durations in non-decreasing order (broadening)."""
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(1),
        zone="kadenz",
        note_count_range=COUNT_MODERATE,
        bl=BL_4_4,
    )
    assert len(patterns) >= 1, "Expected at least 1 kadenz pattern"
    for pattern in patterns:
        for i in range(len(pattern) - 1):
            assert pattern[i] <= pattern[i + 1], (
                f"Kadenz not broadening at index {i}: {pattern}"
            )


def check_fortspinnung_produces_variety() -> None:
    """Fortspinnung moderate 1-bar 4/4: produces multiple distinct patterns."""
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(1, 2),
        zone="fortspinnung",
        note_count_range=COUNT_MODERATE,
        bl=BL_4_4,
    )
    assert len(patterns) >= 3, (
        f"Expected >=3 fortspinnung patterns, got {len(patterns)}"
    )


def check_every_pattern_lies_inside_the_requested_window() -> None:
    """The window is the contract: no returned pattern has fewer than n_min or more than
    n_max notes, for each of the three windows over a full bar. Falsifiable: widen the
    enumerator past `range(n_min, n_max + 1)` and this reports the count that escaped."""
    for window in (COUNT_FEW, COUNT_MODERATE, COUNT_MANY):
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=Fraction(1),
            metre=METRE_4_4,
            zone_onset=Fraction(0),
            zone="fortspinnung",
            note_count_range=window,
            bl=BL_4_4,
        )
        assert patterns, f"no pattern at all for window {window}"
        for pattern in patterns:
            assert window[0] <= len(pattern) <= window[1], (
                f"{len(pattern)} notes escaped the window {window}: {pattern}"
            )


def check_an_inverted_window_is_refused() -> None:
    """REJECT: a (min, max) with max < min, or a min below one, is a caller fault named at
    the door rather than an empty result. Falsifiable: drop the assert and this passes."""
    for bad in ((5, 3), (0, 4)):
        with pytest.raises(AssertionError, match="note_count_range must be"):
            enumerate_rhythm_patterns(
                zone_duration=Fraction(1),
                metre=METRE_4_4,
                zone_onset=Fraction(0),
                zone="fortspinnung",
                note_count_range=bad,
                bl=BL_4_4,
            )


def check_classify_beats_correct() -> None:
    """Quaver pattern at onset 0 in 4/4: beats 1 and 3 are strong."""
    durations: list[Fraction] = [Fraction(1, 8)] * 8
    strong, weak = classify_beats(
        durations=durations,
        zone_onset=Fraction(0),
        metre=METRE_4_4,
    )
    assert strong == [0, 4], f"Expected strong=[0, 4], got {strong}"
    assert weak == [1, 2, 3, 5, 6, 7], f"Expected weak=[1,2,3,5,6,7], got {weak}"


def check_smallest_zone_yields_its_single_note() -> None:
    """A zone one sixteenth long has room for exactly one note, and the enumerator finds it."""
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 16),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        note_count_range=(1, 1),
        bl=BL_4_4,
    )
    # Should produce at least the single-note partition [1/16].
    assert len(patterns) >= 1, "Expected at least 1 pattern for 1/16 zone"
    assert patterns[0] == [Fraction(1, 16)]


# ---------------------------------------------------------------------------
# Rhythmic complementarity scoring tests
# ---------------------------------------------------------------------------


def check_complementarity_no_overlap() -> None:
    """Subject [1/4]*4, CS [1/8]*8: many CS onsets between subject onsets -> score > 0.5."""
    subject_durs: list[Fraction] = [Fraction(1, 4)] * 4
    cs_durs: list[Fraction] = [Fraction(1, 8)] * 8
    score: float = score_rhythmic_complementarity(
        fixed_durations=[subject_durs],
        cs_durations=cs_durs,
        zone_onset=Fraction(0),
    )
    assert score > 0.5, f"Expected score > 0.5, got {score}"


def check_complementarity_full_overlap() -> None:
    """Subject [1/4]*4, CS [1/4]*4 (identical): all CS onsets coincide -> score = 0.0."""
    subject_durs: list[Fraction] = [Fraction(1, 4)] * 4
    cs_durs: list[Fraction] = [Fraction(1, 4)] * 4
    score: float = score_rhythmic_complementarity(
        fixed_durations=[subject_durs],
        cs_durations=cs_durs,
        zone_onset=Fraction(0),
    )
    assert score == 0.0, f"Expected score = 0.0, got {score}"


def check_complementarity_single_onset() -> None:
    """CS = [1/1] (one note): only onset is zone_onset -> return 0.0."""
    subject_durs: list[Fraction] = [Fraction(1, 4)] * 4
    cs_durs: list[Fraction] = [Fraction(1, 1)]
    score: float = score_rhythmic_complementarity(
        fixed_durations=[subject_durs],
        cs_durations=cs_durs,
        zone_onset=Fraction(0),
    )
    assert score == 0.0, f"Expected score = 0.0, got {score}"


# Infrastructure tests (L018 src/__init__ empty, M006 basename uniqueness) live
# once in workflow/tools/lawcheck/lawcheck_test.py, beside the checkers they call.
