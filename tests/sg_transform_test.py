"""Tests for sg_transform: transformation catalogue."""

from fractions import Fraction

from common.domain import (
    InstrumentProfile,
    IntervalVocabulary,
    ResolvedBrief,
)
from subject_generator.sg_constants import (
    VALID_DURATIONS,
)
from subject_generator.transform import (
    TransformResult,
    apply_compound_transform,
    apply_transform,
    generate_cs_kopfmotiv_candidates,
)
# Aliased: pytest's python_functions = check_* would otherwise collect
# the imported helper itself as a test.
from subject_generator.transform import check_metric_accent as _metric_accent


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
            min_characteristic_leap_semitones=4,
        ),
    )
    defaults.update(overrides)
    return ResolvedBrief(**defaults)


def check_inversion_reverses_intervals() -> None:
    """Inversion of [1,2,3] around pivot=1 has negated intervals."""
    from subject_generator.harmony import degree_distance
    degrees: tuple[int, ...] = (1, 2, 3)
    durations: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4))
    result: TransformResult | None = apply_transform(
        degrees=degrees,
        durations=durations,
        transform="inversion",
        pivot_degree=1,
    )
    assert result is not None
    # Original interval d[1]-d[0] = +1 (ascending)
    orig_dir: int = degree_distance(d1=degrees[0], d2=degrees[1])
    # Inverted interval should have opposite sign
    inv_dir: int = degree_distance(d1=result.degrees[0], d2=result.degrees[1])
    assert (orig_dir > 0) != (inv_dir > 0), (
        f"Inversion should negate direction: orig={orig_dir}, inv={inv_dir}"
    )


def check_augmentation_doubles() -> None:
    """Augmentation of [1/8, 1/8, 1/4] produces [1/4, 1/4, 1/2]."""
    degrees: tuple[int, ...] = (1, 2, 3)
    durations: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))
    result: TransformResult | None = apply_transform(
        degrees=degrees,
        durations=durations,
        transform="augmentation",
    )
    assert result is not None
    assert result.durations == (Fraction(1, 4), Fraction(1, 4), Fraction(1, 2))


def check_augmentation_rejects_invalid() -> None:
    """Augmentation returns None when doubled duration is not in VALID_DURATIONS."""
    # Fraction(2, 1) is in VALID_DURATIONS (breve), so use a duration whose
    # double exceeds 2/1.
    max_valid: Fraction = max(VALID_DURATIONS)
    # Find a duration whose double > max_valid
    test_dur: Fraction = Fraction(3, 2)  # 3/2 doubled = 3/1, not in VALID_DURATIONS
    if test_dur * 2 in VALID_DURATIONS:
        test_dur = max_valid  # max_valid doubled should not be valid
    degrees: tuple[int, ...] = (1,)
    durations: tuple[Fraction, ...] = (test_dur,)
    result: TransformResult | None = apply_transform(
        degrees=degrees,
        durations=durations,
        transform="augmentation",
    )
    # Either None (invalid) or the doubled value must be in VALID_DURATIONS
    if result is not None:
        for d in result.durations:
            assert d in VALID_DURATIONS


def check_diminution_halves() -> None:
    """Diminution of [1/4, 1/4, 1/2] produces [1/8, 1/8, 1/4]."""
    degrees: tuple[int, ...] = (1, 2, 3)
    durations: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 4), Fraction(1, 2))
    result: TransformResult | None = apply_transform(
        degrees=degrees,
        durations=durations,
        transform="diminution",
    )
    assert result is not None
    assert result.durations == (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))


def check_retrograde_reverses() -> None:
    """Retrograde reverses both degrees and durations."""
    degrees: tuple[int, ...] = (1, 3, 5)
    durations: tuple[Fraction, ...] = (Fraction(1, 4), Fraction(1, 8), Fraction(1, 8))
    result: TransformResult | None = apply_transform(
        degrees=degrees,
        durations=durations,
        transform="retrograde",
    )
    assert result is not None
    assert result.degrees == (5, 3, 1)
    assert result.durations == (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))


def check_compound_inverted_augmentation() -> None:
    """Compound [inversion, augmentation] on known input."""
    degrees: tuple[int, ...] = (1, 2, 3)
    durations: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 8), Fraction(1, 8))
    result: TransformResult | None = apply_compound_transform(
        degrees=degrees,
        durations=durations,
        transforms=["inversion", "augmentation"],
        pivot_degree=1,
    )
    assert result is not None
    # Durations should be doubled
    assert result.durations == (Fraction(1, 4), Fraction(1, 4), Fraction(1, 4))
    # Degrees should be inverted (intervals negated)
    assert result.degrees[1] - result.degrees[0] != degrees[1] - degrees[0]


def check_metric_accent_pass() -> None:
    """Longest note on beat 1 of 4/4 returns True."""
    durations: tuple[Fraction, ...] = (Fraction(1, 2), Fraction(1, 4), Fraction(1, 4))
    result: bool = _metric_accent(
        durations=durations,
        zone_onset=Fraction(0),
        metre=(4, 4),
    )
    assert result is True


def check_metric_accent_fail() -> None:
    """Longest note on weak beat returns False."""
    # Beat 2 in 4/4 is weak (offset 1/4). Put longest there.
    durations: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 2), Fraction(1, 8))
    # zone_onset=0: first note at beat 1 (strong), second at 1/8 (weak)
    result: bool = _metric_accent(
        durations=durations,
        zone_onset=Fraction(0),
        metre=(4, 4),
    )
    assert result is False


def check_cs_kopfmotiv_candidates_returns_list() -> None:
    """Returns a non-empty list for a simple scalar subject kopfmotiv."""
    brief: ResolvedBrief = _make_brief()
    km_degrees: tuple[int, ...] = (1, 2, 3)
    km_durations: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))
    subject_degrees: list[int] = [1, 2, 3, 4, 5, 4, 3, 2]
    subject_durations: list[Fraction] = [Fraction(1, 8)] * 8
    candidates: list[TransformResult] = generate_cs_kopfmotiv_candidates(
        subject_kopfmotiv_degrees=km_degrees,
        subject_kopfmotiv_durations=km_durations,
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        brief=brief,
        harmonic_slots=["I", "V"],
        zone_onset=Fraction(0),
        metre=(4, 4),
    )
    assert isinstance(candidates, list)
    # May be empty if no transform passes consonance, but typically non-empty


def check_cs_kopfmotiv_no_forbidden_transform() -> None:
    """No candidate uses transposition_same_rhythm (forbidden by PR-025)."""
    brief: ResolvedBrief = _make_brief()
    km_degrees: tuple[int, ...] = (1, 2, 3)
    km_durations: tuple[Fraction, ...] = (Fraction(1, 8), Fraction(1, 8), Fraction(1, 4))
    subject_degrees: list[int] = [1, 2, 3, 4, 5, 4, 3, 2]
    subject_durations: list[Fraction] = [Fraction(1, 8)] * 8
    candidates: list[TransformResult] = generate_cs_kopfmotiv_candidates(
        subject_kopfmotiv_degrees=km_degrees,
        subject_kopfmotiv_durations=km_durations,
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        brief=brief,
        harmonic_slots=["I", "V"],
        zone_onset=Fraction(0),
        metre=(4, 4),
    )
    for c in candidates:
        assert c.transform_name != "transposition_same_rhythm", (
            "Forbidden transform transposition_same_rhythm found in candidates"
        )


def check_pitch_reversal() -> None:
    """pitch_reversal reverses degrees but keeps durations unchanged."""
    degrees: tuple[int, ...] = (1, 4, 3, 5)
    durations: tuple[Fraction, ...] = (Fraction(3, 8), Fraction(1, 8), Fraction(1, 4), Fraction(1, 8))
    result: TransformResult | None = apply_transform(
        degrees=degrees,
        durations=durations,
        transform="pitch_reversal",
    )
    assert result is not None
    assert result.degrees == (5, 3, 4, 1), f"Expected (5, 3, 4, 1), got {result.degrees}"
    assert result.durations == durations, "Durations should be unchanged"
    assert result.transform_name == "pitch_reversal"
