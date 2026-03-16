"""Tests for sg_rhythm_enum: rhythm pattern enumeration."""

import os
from fractions import Fraction

from src.subject_generator.sg_constants import VALID_DURATIONS
from src.subject_generator.sg_rhythm_enum import (
    classify_beats,
    enumerate_rhythm_patterns,
)


# ---------------------------------------------------------------------------
# Spec tests
# ---------------------------------------------------------------------------


def check_running_moderate_4_4() -> None:
    """Running/moderate in 4/4 half-bar returns exactly 4 quavers."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        archetype="running",
        density="moderate",
        metre=(4, 4),
    )
    assert result == [[Fraction(1, 8)] * 4], (
        f"Expected [[1/8]*4], got {result}"
    )


def check_all_patterns_valid_durations() -> None:
    """Every duration in every returned pattern is in VALID_DURATIONS."""
    cases: list[tuple[str, str, Fraction, tuple[int, int]]] = [
        ("running", "moderate", Fraction(1, 2), (4, 4)),
        ("running", "dense", Fraction(1, 4), (4, 4)),
        ("running", "sparse", Fraction(1, 1), (4, 4)),
        ("dotted", "moderate", Fraction(1, 2), (4, 4)),
        ("dotted", "dense", Fraction(1, 4), (4, 4)),
        ("suspensive", "moderate", Fraction(1, 1), (4, 4)),
        ("mixed", "moderate", Fraction(2, 1), (4, 4)),
    ]
    for archetype, density, zone_dur, metre in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            archetype=archetype,
            density=density,
            metre=metre,
            zone_onset=Fraction(1, 2) if archetype == "suspensive" else Fraction(0),
        )
        for pattern in patterns:
            for dur in pattern:
                assert dur in VALID_DURATIONS, (
                    f"Invalid duration {dur} in {archetype}/{density} pattern"
                )


def check_all_patterns_sum_to_zone() -> None:
    """Every returned pattern sums exactly to zone_duration."""
    cases: list[tuple[str, str, Fraction, tuple[int, int]]] = [
        ("running", "moderate", Fraction(1, 2), (4, 4)),
        ("running", "sparse", Fraction(3, 4), (3, 4)),
        ("dotted", "moderate", Fraction(1, 2), (4, 4)),
        ("suspensive", "moderate", Fraction(1, 1), (4, 4)),
        ("mixed", "moderate", Fraction(2, 1), (4, 4)),
    ]
    for archetype, density, zone_dur, metre in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            archetype=archetype,
            density=density,
            metre=metre,
            zone_onset=Fraction(1, 2) if archetype == "suspensive" else Fraction(0),
        )
        for pattern in patterns:
            assert sum(pattern) == zone_dur, (
                f"Pattern sum {sum(pattern)} != {zone_dur} "
                f"for {archetype}/{density}"
            )


def check_dotted_produces_pairs() -> None:
    """Dotted patterns consist of alternating long-short values."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        archetype="dotted",
        density="moderate",
        metre=(4, 4),
    )
    long_val: Fraction = Fraction(3, 16)
    short_val: Fraction = Fraction(1, 16)
    for pattern in result:
        i: int = 0
        while i + 1 < len(pattern):
            assert pattern[i] == long_val, (
                f"Expected long={long_val} at index {i}, got {pattern[i]}"
            )
            assert pattern[i + 1] == short_val, (
                f"Expected short={short_val} at index {i+1}, got {pattern[i+1]}"
            )
            i += 2


def check_classify_beats_correct() -> None:
    """Quaver pattern at onset 0 in 4/4: beats 1 and 3 are strong."""
    durations: list[Fraction] = [Fraction(1, 8)] * 8
    strong, weak = classify_beats(
        durations=durations,
        zone_onset=Fraction(0),
        metre=(4, 4),
    )
    # Onsets: 0, 1/8, 1/4, 3/8, 1/2, 5/8, 3/4, 7/8
    # Strong beats in 4/4: beat_pos % 2 == 0 => onset 0 (idx 0) and 1/2 (idx 4)
    assert strong == [0, 4], f"Expected strong=[0, 4], got {strong}"
    assert weak == [1, 2, 3, 5, 6, 7], f"Expected weak=[1,2,3,5,6,7], got {weak}"


# ---------------------------------------------------------------------------
# Suspensive tests
# ---------------------------------------------------------------------------


def check_suspensive_empty_for_half_bar() -> None:
    """Suspensive with half-bar zone at onset 0 returns empty (no barline)."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        archetype="suspensive",
        density="moderate",
        metre=(4, 4),
        zone_onset=Fraction(0),
    )
    assert result == [], f"Expected [], got {result}"


def check_suspensive_one_bar_zone_at_zero() -> None:
    """Suspensive with 1-bar zone at onset 0: barline at 1 is at zone END, not within."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 1),
        archetype="suspensive",
        density="moderate",
        metre=(4, 4),
        zone_onset=Fraction(0),
    )
    assert result == [], f"Expected [], got {result}"


def check_suspensive_one_bar_zone_at_half() -> None:
    """Suspensive starting at 1/2: barline at 1 is within [1/2, 3/2), returns patterns."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 1),
        archetype="suspensive",
        density="moderate",
        metre=(4, 4),
        zone_onset=Fraction(1, 2),
    )
    assert len(result) > 0, "Expected at least one suspensive pattern"
    for pattern in result:
        assert sum(pattern) == Fraction(1, 1)
        for dur in pattern:
            assert dur in VALID_DURATIONS


# ---------------------------------------------------------------------------
# Mixed tests
# ---------------------------------------------------------------------------


def check_mixed_single_bar_fallback() -> None:
    """Mixed with single-bar zone returns same as running."""
    mixed: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 1),
        archetype="mixed",
        density="moderate",
        metre=(4, 4),
    )
    running: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 1),
        archetype="running",
        density="moderate",
        metre=(4, 4),
    )
    assert mixed == running, f"Mixed single-bar should equal running: {mixed} != {running}"


# ---------------------------------------------------------------------------
# Infrastructure stubs
# ---------------------------------------------------------------------------


def check_init_empty() -> None:
    """L018: src/__init__.py exports no names."""
    import src
    exported: list[str] = [
        name for name in dir(src)
        if not name.startswith("_")
    ]
    assert exported == [], f"src/__init__.py exports names: {exported}"


def check_filenames_unique() -> None:
    """M006: no two .py files under src/ share the same basename."""
    seen: dict[str, str] = {}
    src_root: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "src",
    )
    for dirpath, _dirnames, filenames in os.walk(src_root):
        for filename in filenames:
            if not filename.endswith(".py"):
                continue
            full: str = os.path.join(dirpath, filename)
            if filename in seen:
                assert False, (
                    f"Duplicate basename {filename!r}: "
                    f"{seen[filename]} and {full}"
                )
            seen[filename] = full
