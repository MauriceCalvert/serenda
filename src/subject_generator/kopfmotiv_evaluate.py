"""Rhythm-dependent legality gates and scoring for one Kopfmotiv candidate.

_evaluate_candidate applies the (e) strong-beat chord membership, (f) inversion
consonance and (g) stretto-compatibility gates, then scores a surviving
candidate; _check_stretto_at_offset is its subject-vs-subject / subject-vs-answer
parallel check. Split out of kopfmotiv.py for M008; behaviour unchanged.
"""

from fractions import Fraction

from common.domain import IntervalPoint, ResolvedBrief, VoiceEvent
from subject_generator.answer_generator import generate_answer
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.objective import score_kopfmotiv
from subject_generator.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)
from subject_generator.zones import chord_at_onset
from theory.harmony import combined_safe_intervals
from theory.rhythm_enumerate import classify_beats
from theory.sg_constants import CHORD_TONES


def _check_stretto_at_offset(
    degrees: tuple[int, ...],
    durations: list[Fraction],
    answer_degrees: tuple[int, ...],
    answer_durations: list[Fraction],
    offset: Fraction,
) -> bool:
    """Return True if subject-vs-subject AND subject-vs-answer are clean at offset."""
    # Subject vs subject
    ev_lead: list[VoiceEvent] = build_voice_events(
        degrees=list(degrees),
        durations=durations,
        onset_offset=Fraction(0),
        key="C",
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    ev_follow: list[VoiceEvent] = build_voice_events(
        degrees=list(degrees),
        durations=durations,
        onset_offset=offset,
        key="C",
        reference_reg=CHECKER_CS_REGISTER,
    )
    common: list[Fraction] = find_common_offsets(
        events_a=ev_lead,
        events_b=ev_follow,
    )
    if common:
        points: list[IntervalPoint] = compute_interval_sequence(
            events_a=ev_lead,
            events_b=ev_follow,
            common_offsets=common,
        )
        if detect_parallel_faults(
            points=points,
            treatment="stretto",
            key="C",
            stretto_offset=offset,
        ):
            return False

    # Subject vs answer
    ev_ans: list[VoiceEvent] = build_voice_events(
        degrees=list(answer_degrees),
        durations=answer_durations,
        onset_offset=offset,
        key="C",
        reference_reg=CHECKER_CS_REGISTER,
    )
    common_ans: list[Fraction] = find_common_offsets(
        events_a=ev_lead,
        events_b=ev_ans,
    )
    if common_ans:
        points_ans: list[IntervalPoint] = compute_interval_sequence(
            events_a=ev_lead,
            events_b=ev_ans,
            common_offsets=common_ans,
        )
        if detect_parallel_faults(
            points=points_ans,
            treatment="stretto",
            key="C",
            stretto_offset=offset,
        ):
            return False

    return True


def _evaluate_candidate(
    degrees: tuple[int, ...],
    pitch_levels: tuple[int, ...],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    pattern: list[Fraction],
    span_limit: int,
) -> KopfmotivCandidate | None:
    """Apply rhythm-dependent legality gates; if passed, score and return.

    The degree-only gates (legality: opening, max leap; interest: no_repeat,
    tonic cap, characteristic leap) must already be checked by
    _passes_legality_filters / _passes_interest_filters. The (e)/(f)/(g)
    gates below are legality and apply to every candidate.
    """
    # (e) Strong-beat chord membership
    strong_indices, _ = classify_beats(
        durations=pattern,
        zone_onset=Fraction(0),
        metre=brief.metre,
    )
    for k in strong_indices:
        onset: Fraction = sum(pattern[:k], Fraction(0))
        active_chord: str = chord_at_onset(
            onset=onset,
            harmonic_slots=harmonic_slots,
            brief=brief,
        )
        if degrees[k] not in CHORD_TONES[active_chord]:
            return None

    # (f) Inversion consonance
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    for k in strong_indices:
        if ((degrees[k] - 1) % 7) not in safe_set:
            return None

    # (g) Stretto compatibility
    answer_degs, answer_durs = generate_answer(
        subject_degrees=list(degrees),
        subject_durations=pattern,
        answer_type="tonal",
        opening_degree=brief.opening_degree,
        subject_modulates=False,
        answer_key_path=None,
        home_key=brief.home_key,
    )
    if brief.stretto != "none":
        if not _check_stretto_at_offset(
            degrees=degrees,
            durations=pattern,
            answer_degrees=tuple(answer_degs),
            answer_durations=answer_durs,
            offset=sum(pattern, Fraction(0)),
        ):
            return None

    # Score
    return score_kopfmotiv(
        degrees=degrees,
        pitch_levels=pitch_levels,
        brief=brief,
        harmonic_slots=harmonic_slots,
        durations=pattern,
        answer_degrees=tuple(answer_degs),
        answer_durations=answer_durs,
        span_limit=span_limit,
    )
