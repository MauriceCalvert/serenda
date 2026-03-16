"""Tests for sg_rhythm_enum: rhythm pattern enumeration."""

import os
from fractions import Fraction

from src.subject_generator.sg_constants import VALID_DURATIONS
from src.subject_generator.sg_rhythm_enum import (
    classify_beats,
    enumerate_rhythm_patterns,
)


# ---------------------------------------------------------------------------
# Spec tests — zone-specific
# ---------------------------------------------------------------------------


def check_running_fortspinnung_moderate_4_4() -> None:
    """Running/moderate fortspinnung in 4/4 full bar returns >=2 patterns."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        archetype="running",
        density="moderate",
        metre=(4, 4),
        zone="fortspinnung",
    )
    assert len(result) >= 2, f"Expected >=2 patterns, got {len(result)}"
    assert [Fraction(1, 8)] * 8 in result, "Uniform quaver pattern missing"
    has_crotchet: bool = any(
        Fraction(1, 4) in p for p in result if p != [Fraction(1, 8)] * 8
    )
    assert has_crotchet, "No pillar pattern with a crotchet found"


def check_running_fortspinnung_has_pillar() -> None:
    """At least one fortspinnung pattern has exactly one crotchet among quavers."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        archetype="running",
        density="moderate",
        metre=(4, 4),
        zone="fortspinnung",
    )
    has_single_crotchet: bool = any(
        sum(1 for d in p if d == Fraction(1, 4)) == 1
        and all(d in (Fraction(1, 8), Fraction(1, 4)) for d in p)
        for p in result
    )
    assert has_single_crotchet, "No single-pillar pattern found"


def check_kopfmotiv_long_opening() -> None:
    """Kopfmotiv moderate half-bar 4/4: 2 patterns, first is long-opening."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        archetype="running",
        density="moderate",
        metre=(4, 4),
        zone="kopfmotiv",
    )
    assert len(result) == 2, f"Expected 2 patterns, got {len(result)}: {result}"
    assert result[0] == [Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)], (
        f"Pattern 0 should be [1/4, 1/8, 1/8], got {result[0]}"
    )
    assert result[1] == [Fraction(1, 8)] * 4, (
        f"Pattern 1 should be [1/8]*4, got {result[1]}"
    )


def check_kopfmotiv_sparse_short() -> None:
    """Kopfmotiv sparse half-bar 4/4: 2 patterns."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        archetype="running",
        density="sparse",
        metre=(4, 4),
        zone="kopfmotiv",
    )
    assert len(result) == 2, f"Expected 2 patterns, got {len(result)}: {result}"
    assert [Fraction(1, 2)] in result, "Minim-alone pattern missing"
    assert [Fraction(1, 4), Fraction(1, 4)] in result, "Two-crotchet pattern missing"


def check_kadenz_broadening_moderate() -> None:
    """Kadenz moderate 1-bar 4/4: ends with crotchet + minim."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        archetype="running",
        density="moderate",
        metre=(4, 4),
        zone="kadenz",
    )
    assert len(result) == 1, f"Expected 1 pattern, got {len(result)}: {result}"
    pattern: list[Fraction] = result[0]
    assert pattern[-1] == Fraction(1, 2), (
        f"Final note should be minim (1/2), got {pattern[-1]}"
    )
    assert pattern[-2] == Fraction(1, 4), (
        f"Penult should be crotchet (1/4), got {pattern[-2]}"
    )
    for dur in pattern[:-2]:
        assert dur == Fraction(1, 8), (
            f"Body notes should be quavers (1/8), got {dur}"
        )


def check_kadenz_short_zone_fallback() -> None:
    """Kadenz moderate quarter-bar 4/4: fallback to uniform quavers."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 4),
        archetype="running",
        density="moderate",
        metre=(4, 4),
        zone="kadenz",
    )
    assert len(result) == 1, f"Expected 1 pattern, got {len(result)}: {result}"
    assert result[0] == [Fraction(1, 8), Fraction(1, 8)], (
        f"Expected [1/8, 1/8], got {result[0]}"
    )


# ---------------------------------------------------------------------------
# General validation tests
# ---------------------------------------------------------------------------


def check_all_patterns_valid_durations() -> None:
    """Every duration in every returned pattern is in VALID_DURATIONS."""
    cases: list[tuple[str, str, Fraction, tuple[int, int], str]] = [
        ("running", "moderate", Fraction(1, 2), (4, 4), "fortspinnung"),
        ("running", "dense", Fraction(1, 4), (4, 4), "fortspinnung"),
        ("running", "sparse", Fraction(1, 1), (4, 4), "fortspinnung"),
        ("dotted", "moderate", Fraction(1, 2), (4, 4), "fortspinnung"),
        ("dotted", "dense", Fraction(1, 4), (4, 4), "fortspinnung"),
        ("suspensive", "moderate", Fraction(1, 1), (4, 4), "fortspinnung"),
        ("mixed", "moderate", Fraction(2, 1), (4, 4), "fortspinnung"),
        ("running", "moderate", Fraction(1, 2), (4, 4), "kopfmotiv"),
        ("running", "moderate", Fraction(1, 1), (4, 4), "kadenz"),
    ]
    for archetype, density, zone_dur, metre, zone in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            archetype=archetype,
            density=density,
            metre=metre,
            zone_onset=Fraction(1, 2) if archetype == "suspensive" else Fraction(0),
            zone=zone,
        )
        for pattern in patterns:
            for dur in pattern:
                assert dur in VALID_DURATIONS, (
                    f"Invalid duration {dur} in {archetype}/{density}/{zone} pattern"
                )


def check_all_patterns_sum_to_zone() -> None:
    """Every returned pattern sums exactly to zone_duration."""
    cases: list[tuple[str, str, Fraction, tuple[int, int], str]] = [
        ("running", "moderate", Fraction(1, 2), (4, 4), "fortspinnung"),
        ("running", "sparse", Fraction(3, 4), (3, 4), "fortspinnung"),
        ("dotted", "moderate", Fraction(1, 2), (4, 4), "fortspinnung"),
        ("suspensive", "moderate", Fraction(1, 1), (4, 4), "fortspinnung"),
        ("mixed", "moderate", Fraction(2, 1), (4, 4), "fortspinnung"),
        ("running", "moderate", Fraction(1, 2), (4, 4), "kopfmotiv"),
        ("running", "moderate", Fraction(1, 1), (4, 4), "kadenz"),
    ]
    for archetype, density, zone_dur, metre, zone in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            archetype=archetype,
            density=density,
            metre=metre,
            zone_onset=Fraction(1, 2) if archetype == "suspensive" else Fraction(0),
            zone=zone,
        )
        for pattern in patterns:
            assert sum(pattern) == zone_dur, (
                f"Pattern sum {sum(pattern)} != {zone_dur} "
                f"for {archetype}/{density}/{zone}"
            )


def check_dotted_produces_pairs() -> None:
    """Dotted patterns consist of alternating long-short values."""
    result: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 2),
        archetype="dotted",
        density="moderate",
        metre=(4, 4),
        zone="fortspinnung",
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
        zone="fortspinnung",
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
        zone="fortspinnung",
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
        zone="fortspinnung",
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
        zone="fortspinnung",
    )
    running: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 1),
        archetype="running",
        density="moderate",
        metre=(4, 4),
        zone="fortspinnung",
    )
    # Mixed single-bar should equal running (uniform pattern at minimum).
    # Both now include pillar variants, so compare the uniform subset.
    assert mixed[0] == running[0], (
        f"Mixed single-bar first pattern should equal running first: {mixed[0]} != {running[0]}"
    )


# ---------------------------------------------------------------------------
# Infrastructure stubs
# ---------------------------------------------------------------------------


def check_init_empty() -> None:
    """L018: src/__init__.py must be empty (no re-exports)."""
    from pathlib import Path
    init_path = Path(__file__).parent.parent / "src" / "__init__.py"
    content = init_path.read_text(encoding="utf-8").strip()
    assert content == "", f"src/__init__.py must be empty, found: {content!r}"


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
            if filename == "__init__.py":
                continue
            full: str = os.path.join(dirpath, filename)
            if filename in seen:
                assert False, (
                    f"Duplicate basename {filename!r}: "
                    f"{seen[filename]} and {full}"
                )
            seen[filename] = full
