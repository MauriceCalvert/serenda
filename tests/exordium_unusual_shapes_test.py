"""Regression for #0021: unusual subject shapes traverse exordium cleanly.

Affect-owned gesture admission (#0027) lets an affect admit head gestures
the enumerator's interest gates reject -- repeated-note (hold) heads and
all-step heads. #0021 was a degree/pitch-level desync that the exordium's
L025 assert (degrees_to_midi_with_octave) caught on such unusual shapes;
its root cause was the CS CP-SAT solver parking prefix-internal pitch
levels off their degrees. These tests drive both unusual heads through the
real answer derivation, the real CS solver, and the real exordium recipe
interpreter, proving the books balance (no L025 assertion) on the very
shapes an allow-list can admit.
"""

import random
from fractions import Fraction

from common.domain import (
    GeneratedSubjectPair,
    InstrumentProfile,
    IntervalVocabulary,
    ResolvedBrief,
    SubjectZones,
)
from exordium.exordium_writer import _build_exordium_events
from exordium.exordium_recipe import _answer_pitch_levels
from subject_generator.answer_generator import generate_answer
from subject_generator.continuation import _semitones_to_diatonic_leap
from subject_generator.countersubject import generate_countersubject
from subject_generator.harmony import compute_pitch_levels
from subject_generator.layer1_harmony import build_harmonic_skeleton
from subject_generator.metre import bar_length, build_onset_list
from subject_generator.sg_constants import (
    ASCENDING_BONUS,
    CONTRARY_MOTION_BONUS,
    FIGURE_WEIGHT,
    LEAP_BONUS,
    OBLIQUE_MOTION_BONUS,
    OSCILLATION_PENALTY,
    SPAN_BONUS,
    SPAN_EXCESS_PENALTY,
    SPAN_SOFT_LIMIT,
)
from subject_generator.solver import FixedVoice, ObjectiveWeights
from subject_generator.zones import compute_zone_boundaries

# All-step head into a small arch; repeated-note (hold) head. Both are
# enumerator interest-gate failures (characteristic_leap and no_repeat
# respectively) and both are exactly what an affect allow-list can admit.
_ALL_STEP_SUBJECT: list[int] = [1, 2, 3, 4, 3, 2, 1, 5]
_HOLD_HEAD_SUBJECT: list[int] = [1, 1, 2, 3, 2, 1, 7, 1]
_DURATIONS: list[Fraction] = [Fraction(1, 4)] * 8
_OPENING_OCTAVE: int = 4


def _make_brief(
    exordium: str = "standard_exposition",
) -> ResolvedBrief:
    """Minimal invention brief with a populated interval vocabulary."""
    return ResolvedBrief(
        genre="invention",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        metre=(4, 4),
        voice_count=2,
        subject_length_bars=2,
        inversion_distances=[7],
        stretto="none",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=_OPENING_OCTAVE,
        codetta="none",
        subject_modulates=False,
        answer_interval=5,
        exordium=exordium,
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
            step_bias=0.0,
            max_leap_semitones=12,
            ascending_bias=0.5,
            chromaticism="none",
            min_characteristic_leap_semitones=4,
        ),
    )


def _is_degree_consistent(
    degrees: list[int],
    pitch_levels: list[int],
    opening_degree: int,
) -> bool:
    """L025 invariant: every (degree, pitch_level) agrees mod the diatonic scale."""
    base_pos: int = _OPENING_OCTAVE * 7 + (opening_degree - 1)
    return all(
        (base_pos + pl) % 7 + 1 == deg
        for deg, pl in zip(degrees, pitch_levels)
    )


def _pair_from_subject(
    subject: list[int],
) -> GeneratedSubjectPair:
    """Build a pair around an unusual subject head with a real tonal answer."""
    subject_pls: list[int] = compute_pitch_levels(subject)
    answer_degrees, answer_durations = generate_answer(
        subject_degrees=subject,
        subject_durations=_DURATIONS,
        answer_type="tonal",
        opening_degree=1,
        subject_modulates=False,
        answer_key_path=None,
        home_key="C",
    )
    cs_degrees: list[int] = [((d - 1 + 2) % 7) + 1 for d in subject]
    cs_pls: list[int] = compute_pitch_levels(cs_degrees)
    return GeneratedSubjectPair(
        subject_degrees=subject,
        subject_durations=_DURATIONS,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        answer_type="tonal",
        cs1_degrees=cs_degrees,
        cs1_durations=_DURATIONS,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=subject_pls,
        cs1_pitch_levels=cs_pls,
        cs2_pitch_levels=None,
        zones=compute_zone_boundaries(km_notes=4, fort_notes=2, kad_notes=2),
        home_key="C",
        metre=(4, 4),
        stretto_offset=Fraction(1),
    )


def check_all_step_head_traverses_exordium() -> None:
    """An all-step head renders through every exordium recipe without an L025 fault."""
    pair: GeneratedSubjectPair = _pair_from_subject(subject=_ALL_STEP_SUBJECT)
    for recipe in ("standard_exposition", "inverted_answer", "stretto_exposition"):
        events = _build_exordium_events(pair=pair, brief=_make_brief(exordium=recipe))
        assert len(events) > 0, f"recipe {recipe} produced no events"


def check_hold_head_traverses_exordium() -> None:
    """A repeated-note (hold) head renders through every exordium recipe cleanly."""
    pair: GeneratedSubjectPair = _pair_from_subject(subject=_HOLD_HEAD_SUBJECT)
    for recipe in ("standard_exposition", "inverted_answer", "stretto_exposition"):
        events = _build_exordium_events(pair=pair, brief=_make_brief(exordium=recipe))
        assert len(events) > 0, f"recipe {recipe} produced no events"


def check_answer_pitch_levels_consistent_for_unusual_heads() -> None:
    """The answer's derived pitch levels stay degree-consistent for both heads."""
    for subject in (_ALL_STEP_SUBJECT, _HOLD_HEAD_SUBJECT):
        pair: GeneratedSubjectPair = _pair_from_subject(subject=subject)
        answer_pls: list[int] = _answer_pitch_levels(pair=pair)
        assert _is_degree_consistent(
            degrees=list(pair.answer_degrees),
            pitch_levels=answer_pls,
            opening_degree=pair.answer_degrees[0],
        ), f"answer pitch levels desync for subject {subject}"


def check_real_cs_solver_pitch_levels_degree_consistent() -> None:
    """#0021 fix site: the real CS solver returns degree-consistent levels.

    Pre-fix, prefix-internal transitions were unlinked and the objective
    parked the CS pitch levels on a shape inconsistent with the degrees;
    the exordium's L025 assert then fired. This drives the actual solver
    on the all-step head and asserts the invariant the fix guarantees.
    """
    subject: list[int] = _ALL_STEP_SUBJECT
    brief: ResolvedBrief = _make_brief()
    rng: random.Random = random.Random(7)
    harmonic_slots: list[str] = build_harmonic_skeleton(
        brief=brief,
        length_bars=2,
        rng=rng,
    )
    fixed_subject: FixedVoice = FixedVoice(
        degrees=subject,
        durations=_DURATIONS,
        onsets=build_onset_list(durations=_DURATIONS),
        distance=7,
    )
    weights: ObjectiveWeights = ObjectiveWeights(
        figure_weight=FIGURE_WEIGHT,
        oscillation_penalty=OSCILLATION_PENALTY,
        ascending_bonus=ASCENDING_BONUS,
        contrary_motion_bonus=CONTRARY_MOTION_BONUS,
        oblique_motion_bonus=OBLIQUE_MOTION_BONUS,
        span_bonus=SPAN_BONUS,
        leap_bonus=LEAP_BONUS,
        span_excess_penalty=SPAN_EXCESS_PENALTY,
        span_soft_limit=SPAN_SOFT_LIMIT,
        stepwise_bonus=0,
    )
    result = generate_countersubject(
        brief=brief,
        subject_degrees=subject,
        subject_durations=_DURATIONS,
        km_degrees=tuple(subject[:4]),
        km_durations=tuple(_DURATIONS[:4]),
        fixed_voices=[fixed_subject],
        harmonic_slots=harmonic_slots,
        objective_weights=weights,
        max_leap_diatonic=_semitones_to_diatonic_leap(max_leap_semitones=12),
        rng=rng,
        zones=compute_zone_boundaries(km_notes=4, fort_notes=2, kad_notes=2),
        stretto_offset=Fraction(1),
    )
    assert result is not None, "CS solve infeasible for the all-step head fixture"
    cs_degrees, cs_pls, _cs_durations, _transform = result
    assert _is_degree_consistent(
        degrees=cs_degrees,
        pitch_levels=cs_pls,
        opening_degree=cs_degrees[0],
    ), f"CS degrees {cs_degrees} desync from pitch levels {cs_pls}"
