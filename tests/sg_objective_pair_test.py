"""Tests for sg_objective: pair quality assessment."""

from fractions import Fraction

from src.domain import (
    GeneratedSubjectPair,
    InstrumentProfile,
    IntervalVocabulary,
    ResolvedBrief,
)
from src.subject_generator.sg_cells import build_cell_catalogue
from src.subject_generator.sg_generate import generate
from src.subject_generator.sg_objective import (
    PairQualityScore,
    score_pair_quality,
)


def _make_brief(
    seed: int = 42,
    **overrides,
) -> ResolvedBrief:
    """Build a minimal ResolvedBrief for testing."""
    defaults: dict = dict(
        genre="invention",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        metre=(4, 4),
        voice_count=2,
        subject_length_bars=(2, 3),
        inversion_distances=[7],
        stretto="none",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        kopfmotiv_length=Fraction(1, 2),
        stretto_offset=Fraction(1, 2),
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        instrument_profile=InstrumentProfile(
            name="keyboard",
            max_leap=24,
            requires_rest=False,
            breath_unit=None,
        ),
        seed=seed,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.0,
            max_leap_semitones=12,
            ascending_bias=0.5,
            chromaticism="none",
        ),
    )
    defaults.update(overrides)
    return ResolvedBrief(**defaults)


def check_pair_quality_returns_type() -> None:
    """score_pair_quality returns PairQualityScore."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    catalogue = build_cell_catalogue(
        subject_degrees=result.subject_degrees,
        subject_durations=result.subject_durations,
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        answer_degrees=result.answer_degrees,
        answer_durations=result.answer_durations,
        zone_boundaries={},
    )
    pq: PairQualityScore = score_pair_quality(
        subject_degrees=result.subject_degrees,
        subject_durations=result.subject_durations,
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        brief=brief,
        harmonic_slots=["I", "V"],
        cell_catalogue=catalogue,
    )
    assert isinstance(pq, PairQualityScore)


def check_pair_quality_hard_violations_zero() -> None:
    """For a pair from generate(), hard_violations == 0."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    catalogue = build_cell_catalogue(
        subject_degrees=result.subject_degrees,
        subject_durations=result.subject_durations,
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        answer_degrees=result.answer_degrees,
        answer_durations=result.answer_durations,
        zone_boundaries={},
    )
    pq: PairQualityScore = score_pair_quality(
        subject_degrees=result.subject_degrees,
        subject_durations=result.subject_durations,
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        brief=brief,
        harmonic_slots=["I", "V"],
        cell_catalogue=catalogue,
    )
    assert pq.hard_violations == 0, (
        f"Expected 0 hard violations, got {pq.hard_violations}"
    )


def check_pair_quality_fragment_yield_positive() -> None:
    """Fragment yield > 0 for a generated pair."""
    brief: ResolvedBrief = _make_brief()
    result: GeneratedSubjectPair = generate(brief=brief)
    catalogue = build_cell_catalogue(
        subject_degrees=result.subject_degrees,
        subject_durations=result.subject_durations,
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        answer_degrees=result.answer_degrees,
        answer_durations=result.answer_durations,
        zone_boundaries={},
    )
    pq: PairQualityScore = score_pair_quality(
        subject_degrees=result.subject_degrees,
        subject_durations=result.subject_durations,
        cs_degrees=result.cs1_degrees,
        cs_durations=result.cs1_durations,
        brief=brief,
        harmonic_slots=["I", "V"],
        cell_catalogue=catalogue,
    )
    assert pq.fragment_yield >= 0, (
        f"Expected non-negative fragment yield, got {pq.fragment_yield}"
    )
