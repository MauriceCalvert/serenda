"""Tests for sg_kopfmotiv: exhaustive Kopfmotiv search."""

import random
from fractions import Fraction

from common.domain import InstrumentProfile, IntervalVocabulary, ResolvedBrief
from subject_generator.sg_constants import (
    CHORD_TONES,
    KM_TONIC_MAX_COUNT,
    KOPFMOTIV_SPAN_FUGUE,
)
from subject_generator.harmony import semitones
from subject_generator.kopfmotiv import (
    search_kopfmotiv,
)
from subject_generator.objective import KopfmotivCandidate, rank_candidates


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_brief(
    opening_degree: int = 1,
    stretto: str = "none",
    mode: str = "major",
    metre: tuple[int, int] = (4, 4),
    max_leap_semitones: int = 12,
    step_bias: float = 0.0,
) -> ResolvedBrief:
    """Build a minimal ResolvedBrief for testing."""
    return ResolvedBrief(
        genre="invention",
        affect="Freude",
        mode=mode,
        home_key="C" if mode == "major" else "Am",
        subject_key_path=["C"] if mode == "major" else ["Am"],
        answer_key_path=None,
        archetype="scalar",
        metre=metre,
        voice_count=2,
        subject_length_bars=(2, 4),
        inversion_distances=[7],
        stretto=stretto,
        opening_degree=opening_degree,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        answer_interval=5,
        exordium="standard_exposition",
        instrument_profile=InstrumentProfile(
            name="keyboard",
            max_leap=24,
            requires_rest=False,
            breath_unit=None,
        ),
        seed=42,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=step_bias,
            max_leap_semitones=max_leap_semitones,
            ascending_bias=0.5,
            chromaticism="none",
            min_characteristic_leap_semitones=4,
        ),
    )


def _search(
    brief: ResolvedBrief | None = None,
    **kwargs,
) -> list[KopfmotivCandidate]:
    """Run search_kopfmotiv with sensible defaults."""
    if brief is None:
        brief = _make_brief(**kwargs)
    # Default test pattern: 3 eighth notes (minimal kopfmotiv).
    rhythm_patterns: list[list[Fraction]] = [
        [Fraction(1, 8)] * 3
    ]
    harmonic_slots: list[str] = ["I"] if brief.mode == "major" else ["i"]
    rng: random.Random = random.Random(brief.seed)
    return search_kopfmotiv(
        brief=brief,
        harmonic_slots=harmonic_slots,
        rhythm_patterns=rhythm_patterns,
        rng=rng,
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def check_exhaustive_finds_all_valid() -> None:
    """Search returns candidates passing the as-built hard gates only.

    Span, direction change, and closing chord tone migrated from hard
    filters to _score_melodic_quality components; the hard gates are:
    no consecutive repeats, opening degree, max leap, tonic cap.
    """
    brief: ResolvedBrief = _make_brief(
        opening_degree=1,
        stretto="none",
    )
    result: list[KopfmotivCandidate] = _search(brief=brief)
    assert len(result) > 0, "Expected a non-empty candidate pool"
    for c in result:
        assert c.degrees[0] == 1
        for i in range(len(c.degrees) - 1):
            assert c.degrees[i] != c.degrees[i + 1], (
                f"Consecutive repeat in {c.degrees}"
            )
        tonic_count: int = sum(1 for d in c.degrees if d == 1)
        assert tonic_count <= KM_TONIC_MAX_COUNT, (
            f"Tonic cap violated in {c.degrees}"
        )


def check_exhaustive_3_note_finds_valid() -> None:
    """For 3-note Kopfmotiv with stretto=none, search returns valid candidates."""
    brief: ResolvedBrief = _make_brief(
        opening_degree=1,
        stretto="none",
    )
    result: list[KopfmotivCandidate] = _search(brief=brief)
    assert len(result) > 0, "Expected some 3-note candidates with stretto=none"

    for c in result:
        assert c.degrees[0] == 1
        assert all(1 <= d <= 7 for d in c.degrees)


def check_opening_degree_filter() -> None:
    """All returned candidates have d[0] == opening_degree."""
    brief: ResolvedBrief = _make_brief(opening_degree=5)
    result: list[KopfmotivCandidate] = _search(brief=brief)
    for c in result:
        assert c.degrees[0] == 5, f"Expected d[0]==5, got {c.degrees[0]}"


def check_span_is_soft_not_hard() -> None:
    """Span is a melodic-score component, not a hard filter.

    The pool may contain candidates wider than the old caps; the span
    limit only shapes _score_melodic_quality. (Migration documented in
    kopfmotiv.py _passes_legality_filters / _passes_interest_filters.)
    """
    brief: ResolvedBrief = _make_brief(stretto="required")
    result: list[KopfmotivCandidate] = _search(brief=brief)
    assert len(result) > 0
    spans: list[int] = []
    for c in result:
        span: int = semitones(degree=max(c.degrees), mode="major") - semitones(
            degree=min(c.degrees), mode="major"
        )
        spans.append(span)
    assert any(s > KOPFMOTIV_SPAN_FUGUE for s in spans), (
        "Expected at least one candidate wider than the old hard cap — "
        "if this fails, span became a hard filter again and "
        "check_exhaustive_finds_all_valid needs updating"
    )


def check_direction_change_is_soft_not_hard() -> None:
    """Monotone candidates are admitted; reversals only affect scoring."""
    result: list[KopfmotivCandidate] = _search()
    assert len(result) > 0
    monotone: list[tuple[int, ...]] = []
    for c in result:
        diffs: list[int] = [
            c.degrees[i] - c.degrees[i - 1] for i in range(1, len(c.degrees))
        ]
        if all(d > 0 for d in diffs) or all(d < 0 for d in diffs):
            monotone.append(c.degrees)
    assert monotone, (
        "Expected monotone candidates in the pool — direction change "
        "migrated to scoring and must not be a hard filter"
    )


def check_closing_degree_is_soft_not_hard() -> None:
    """Closing chord tone is a scoring component, not a hard filter."""
    closing_set: frozenset[int] = CHORD_TONES["I"] | CHORD_TONES["V"]
    result: list[KopfmotivCandidate] = _search()
    assert len(result) > 0
    assert any(c.degrees[-1] not in closing_set for c in result), (
        "Expected candidates closing off I|V chord tones — closing "
        "strength migrated to scoring and must not be a hard filter"
    )


def check_max_leap_filter() -> None:
    """With max_leap_semitones=4, no candidate has an interval exceeding 4 semitones."""
    brief: ResolvedBrief = _make_brief(max_leap_semitones=4)
    result: list[KopfmotivCandidate] = _search(brief=brief)
    for c in result:
        for i in range(len(c.degrees) - 1):
            st_a: int = semitones(degree=c.degrees[i], mode="major")
            st_b: int = semitones(degree=c.degrees[i + 1], mode="major")
            assert abs(st_b - st_a) <= 4, (
                f"Leap {abs(st_b - st_a)} > 4 in {c.degrees}"
            )


def check_all_degrees_in_range() -> None:
    """All degree values in all returned candidates are in [1, 7]."""
    result: list[KopfmotivCandidate] = _search()
    for c in result:
        for d in c.degrees:
            assert 1 <= d <= 7, f"Degree {d} out of range in {c.degrees}"


def check_rank_candidates_descending_score() -> None:
    """rank_candidates sorts by weighted score, descending, both genres.

    Genre priorities live in the score weights; components only break
    ties. search_kopfmotiv itself returns a per-rhythm-best pool that
    is deliberately seed-shuffled, so pool ORDER is not a contract —
    only rank_candidates ordering is.
    """
    pool: list[KopfmotivCandidate] = _search(brief=_make_brief(stretto="expected"))
    assert len(pool) >= 2, "Need at least two candidates to test ranking"
    for genre_type in ("fugue", "invention"):
        ranked: list[KopfmotivCandidate] = rank_candidates(
            candidates=pool,
            genre_type=genre_type,
        )
        assert sorted(ranked, key=lambda c: c.score, reverse=True) == ranked or all(
            ranked[i].score >= ranked[i + 1].score for i in range(len(ranked) - 1)
        ), f"rank_candidates({genre_type}) must sort by score descending"
        assert len(ranked) == len(pool)


def check_search_pool_is_per_rhythm_best() -> None:
    """The returned pool has at most one candidate per rhythm pattern
    (plus backfill up to KOPFMOTIV_MIN_POOL with distinct degree heads)."""
    result: list[KopfmotivCandidate] = _search()
    assert len(result) > 0
    rhythms: list[tuple[Fraction, ...]] = [c.durations for c in result]
    heads: list[tuple[int, ...]] = [c.degrees for c in result]
    # Either rhythms are unique, or extras were backfilled with unique heads.
    assert len(set(rhythms)) == len(rhythms) or len(set(heads)) == len(heads)
