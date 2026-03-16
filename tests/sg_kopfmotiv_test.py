"""Tests for sg_kopfmotiv: exhaustive Kopfmotiv search."""

import random
from fractions import Fraction

from src.domain import InstrumentProfile, IntervalVocabulary, ResolvedBrief
from src.subject_generator.sg_constants import (
    CHORD_TONES,
    KOPFMOTIV_SPAN_FUGUE,
    KOPFMOTIV_SPAN_INV,
)
from src.subject_generator.sg_harmony import semitones
from src.subject_generator.sg_kopfmotiv import (
    search_kopfmotiv,
)
from src.subject_generator.sg_objective import KopfmotivCandidate


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_brief(
    opening_degree: int = 1,
    stretto: str = "none",
    mode: str = "major",
    metre: tuple[int, int] = (4, 4),
    kopfmotiv_length: Fraction = Fraction(1, 2),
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
        kopfmotiv_length=kopfmotiv_length,
        stretto_offset=kopfmotiv_length,
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        instrument_profile=InstrumentProfile(
            name="keyboard",
            max_leap=24,
            requires_rest=False,
            breath_unit=None,
        ),
        seed=42,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        rhythm_density="moderate",
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=step_bias,
            max_leap_semitones=max_leap_semitones,
            ascending_bias=0.5,
            chromaticism="none",
        ),
    )


def _search(
    brief: ResolvedBrief | None = None,
    **kwargs,
) -> list[KopfmotivCandidate]:
    """Run search_kopfmotiv with sensible defaults."""
    if brief is None:
        brief = _make_brief(**kwargs)
    # 2-note Kopfmotiv: half-bar at moderate density = 4 quavers... wait, for
    # 2-note we need kopfmotiv_length that gives 2 notes at the density.
    # moderate = 1/8, so 2 notes = 2/8 = 1/4 duration.
    # But we built kopfmotiv_length=1/2 by default, giving 4 notes.
    # For 2-note, override kopfmotiv_length=1/4.
    rhythm_patterns: list[list[Fraction]] = [
        [Fraction(1, 8)] * int(brief.kopfmotiv_length / Fraction(1, 8))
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
    """For 2-note Kopfmotiv, search returns all candidates passing filters."""
    brief: ResolvedBrief = _make_brief(
        opening_degree=1,
        stretto="none",
        kopfmotiv_length=Fraction(1, 4),
    )
    result: list[KopfmotivCandidate] = _search(brief=brief)

    # Independently count: d[0]==1, d[-1] in I|V chord tones, direction change exists.
    # With only 2 notes, direction change requires d[0] != d[1] (no reversal possible
    # with 2 notes unless we count any non-zero interval). The direction change filter
    # requires at least one sign change in the sign sequence, which for 2 notes is
    # impossible (only one interval). So all 2-note candidates should fail the direction
    # change filter, returning 0 results.
    # Actually re-checking: _check_direction_change looks for different non-zero signs.
    # With 2 notes there's only 1 sign. So no direction change is possible.
    # This means 0 candidates pass, which is correct for 2 notes.
    assert len(result) == 0, (
        f"Expected 0 candidates for 2-note (no direction change possible), "
        f"got {len(result)}"
    )


def check_exhaustive_3_note_finds_valid() -> None:
    """For 3-note Kopfmotiv with stretto=none, search returns valid candidates."""
    brief: ResolvedBrief = _make_brief(
        opening_degree=1,
        stretto="none",
        kopfmotiv_length=Fraction(3, 8),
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


def check_span_filter_fugue() -> None:
    """With stretto=required, all candidates have span <= KOPFMOTIV_SPAN_FUGUE."""
    brief: ResolvedBrief = _make_brief(stretto="required")
    result: list[KopfmotivCandidate] = _search(brief=brief)
    for c in result:
        min_d: int = min(c.degrees)
        max_d: int = max(c.degrees)
        span: int = semitones(degree=max_d, mode="major") - semitones(
            degree=min_d, mode="major"
        )
        assert span <= KOPFMOTIV_SPAN_FUGUE, (
            f"Span {span} > {KOPFMOTIV_SPAN_FUGUE} for {c.degrees}"
        )


def check_span_filter_invention() -> None:
    """With stretto=optional, all candidates have span <= KOPFMOTIV_SPAN_INV."""
    brief: ResolvedBrief = _make_brief(stretto="optional")
    result: list[KopfmotivCandidate] = _search(brief=brief)
    for c in result:
        min_d: int = min(c.degrees)
        max_d: int = max(c.degrees)
        span: int = semitones(degree=max_d, mode="major") - semitones(
            degree=min_d, mode="major"
        )
        assert span <= KOPFMOTIV_SPAN_INV, (
            f"Span {span} > {KOPFMOTIV_SPAN_INV} for {c.degrees}"
        )


def check_direction_change() -> None:
    """Every candidate has at least one direction reversal."""
    result: list[KopfmotivCandidate] = _search()
    for c in result:
        signs: list[int] = []
        for i in range(1, len(c.degrees)):
            diff: int = c.degrees[i] - c.degrees[i - 1]
            if diff > 0:
                signs.append(1)
            elif diff < 0:
                signs.append(-1)
        nonzero: list[int] = [s for s in signs if s != 0]
        assert len(set(nonzero)) >= 2, (
            f"No direction change in {c.degrees}: signs={signs}"
        )


def check_closing_degree_filter() -> None:
    """All returned candidates have d[-1] in CHORD_TONES I|V."""
    closing_set: frozenset[int] = CHORD_TONES["I"] | CHORD_TONES["V"]
    result: list[KopfmotivCandidate] = _search()
    for c in result:
        assert c.degrees[-1] in closing_set, (
            f"d[-1]={c.degrees[-1]} not in I|V chord tones for {c.degrees}"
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


def check_ranking_fugue_prefers_stretto() -> None:
    """For fugue, top candidate has highest stretto count among equal inversion keys."""
    brief: ResolvedBrief = _make_brief(stretto="expected")
    result: list[KopfmotivCandidate] = _search(brief=brief)
    if len(result) < 2:
        return  # not enough candidates to test ranking
    # Verify descending stretto order (primary sort key for fugue)
    for i in range(len(result) - 1):
        assert result[i].n_clean_stretto_offsets >= result[i + 1].n_clean_stretto_offsets or (
            result[i].n_clean_stretto_offsets == result[i + 1].n_clean_stretto_offsets
        ), "Fugue ranking should prioritise stretto count"


def check_ranking_invention_prefers_sequence() -> None:
    """For invention, top candidate has highest transposable levels."""
    brief: ResolvedBrief = _make_brief(stretto="optional")
    result: list[KopfmotivCandidate] = _search(brief=brief)
    if len(result) < 2:
        return
    for i in range(len(result) - 1):
        assert result[i].n_transposable_levels >= result[i + 1].n_transposable_levels or (
            result[i].n_transposable_levels == result[i + 1].n_transposable_levels
        ), "Invention ranking should prioritise transposable levels"
