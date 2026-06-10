"""Tests for sg_rhythm_enum: partition-based rhythm pattern enumeration."""

import os
from fractions import Fraction

from subject_generator.sg_constants import VALID_DURATIONS
from subject_generator.rhythm_enum import (
    classify_beats,
    enumerate_rhythm_patterns,
    score_rhythmic_complementarity,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

METRE_4_4: tuple[int, int] = (4, 4)
BL_4_4: Fraction = Fraction(1)
NPB_MODERATE: tuple[int, int] = (3, 5)
NPB_SPARSE: tuple[int, int] = (2, 3)
NPB_DENSE: tuple[int, int] = (5, 7)


# ---------------------------------------------------------------------------
# Partition-based enumeration tests
# ---------------------------------------------------------------------------


def check_patterns_sum_to_zone_duration() -> None:
    """Every returned pattern sums exactly to zone_duration."""
    cases: list[tuple[Fraction, str, tuple[int, int]]] = [
        (Fraction(1, 2), "kopfmotiv", NPB_MODERATE),
        (Fraction(1, 2), "fortspinnung", NPB_MODERATE),
        (Fraction(1), "kadenz", NPB_MODERATE),
        (Fraction(1), "fortspinnung", NPB_DENSE),
        (Fraction(3, 4), "fortspinnung", NPB_SPARSE),
    ]
    for zone_dur, zone, npb in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            metre=METRE_4_4,
            zone_onset=Fraction(0),
            zone=zone,
            notes_per_bar=npb,
            bl=BL_4_4,
        )
        for pattern in patterns:
            assert sum(pattern) == zone_dur, (
                f"Pattern sum {sum(pattern)} != {zone_dur} for {zone}/{npb}"
            )


def check_all_durations_valid() -> None:
    """Every duration in every returned pattern is in VALID_DURATIONS."""
    cases: list[tuple[Fraction, str, tuple[int, int]]] = [
        (Fraction(1, 2), "kopfmotiv", NPB_MODERATE),
        (Fraction(1, 2), "fortspinnung", NPB_MODERATE),
        (Fraction(1), "kadenz", NPB_MODERATE),
        (Fraction(1), "fortspinnung", NPB_DENSE),
    ]
    for zone_dur, zone, npb in cases:
        patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
            zone_duration=zone_dur,
            metre=METRE_4_4,
            zone_onset=Fraction(0),
            zone=zone,
            notes_per_bar=npb,
            bl=BL_4_4,
        )
        for pattern in patterns:
            for dur in pattern:
                assert dur in VALID_DURATIONS, (
                    f"Invalid duration {dur} in {zone}/{npb} pattern"
                )


def check_no_duplicate_patterns() -> None:
    """No two patterns in the same enumeration are identical."""
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        notes_per_bar=NPB_MODERATE,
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
        notes_per_bar=NPB_MODERATE,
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
        notes_per_bar=NPB_MODERATE,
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
        notes_per_bar=NPB_MODERATE,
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
        notes_per_bar=NPB_MODERATE,
        bl=BL_4_4,
    )
    assert len(patterns) >= 3, (
        f"Expected >=3 fortspinnung patterns, got {len(patterns)}"
    )


def check_sparse_fewer_notes() -> None:
    """Sparse notes_per_bar produces patterns with fewer notes than moderate."""
    sparse: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        notes_per_bar=NPB_SPARSE,
        bl=BL_4_4,
    )
    moderate: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        notes_per_bar=NPB_MODERATE,
        bl=BL_4_4,
    )
    max_sparse: int = max(len(p) for p in sparse)
    min_moderate: int = min(len(p) for p in moderate)
    assert max_sparse <= min_moderate + 1, (
        f"Sparse max notes {max_sparse} should not greatly exceed "
        f"moderate min notes {min_moderate}"
    )


def check_dense_more_notes() -> None:
    """Dense notes_per_bar produces patterns with more notes than moderate."""
    dense: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        notes_per_bar=NPB_DENSE,
        bl=BL_4_4,
    )
    moderate: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        notes_per_bar=NPB_MODERATE,
        bl=BL_4_4,
    )
    min_dense: int = min(len(p) for p in dense)
    max_moderate: int = max(len(p) for p in moderate)
    assert min_dense >= max_moderate - 1, (
        f"Dense min notes {min_dense} should not be much less than "
        f"moderate max notes {max_moderate}"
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


def check_empty_zone_returns_empty() -> None:
    """Very small zone with high notes_per_bar that yields no valid partitions."""
    # 1/16 zone with notes_per_bar (5,7) -> needs 1 note minimum, should find 1/16.
    patterns: list[list[Fraction]] = enumerate_rhythm_patterns(
        zone_duration=Fraction(1, 16),
        metre=METRE_4_4,
        zone_onset=Fraction(0),
        zone="fortspinnung",
        notes_per_bar=(5, 7),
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
