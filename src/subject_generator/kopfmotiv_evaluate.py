"""Rhythm-dependent legality gates and scoring for one Kopfmotiv candidate.

_evaluate_candidate applies the (e) strong-beat chord membership, (f) inversion
consonance and (g) stretto-compatibility gates, then scores a surviving
candidate; _check_stretto_at_offset is its subject-vs-subject / subject-vs-answer
parallel check. Split out of kopfmotiv.py for M008; behaviour unchanged.
"""

from fractions import Fraction

from common.domain import ResolvedBrief
from subject_generator.answer_generator import generate_answer
from subject_generator.km_types import KopfmotivCandidate
from subject_generator.objective import score_kopfmotiv
from subject_generator.zones import chord_at_onset
from theory.harmony import combined_safe_intervals
from theory.rhythm_enumerate import classify_beats
from theory.sg_constants import (
    CHORD_TONES,
    LONG_NOTE_MIN_DURATION,
    SUBJECT_LONG_NOTE_FRACTION_MAX,
)


def _long_note_fraction(durations: list[Fraction]) -> float:
    """Fraction of notes that are a quarter (LONG_NOTE_MIN_DURATION) or longer.

    The rhythm gate's measure (subject_gate_and_pick.md). A sustained opening note keeps
    this low (one long note among many short); a minim/quarter-DOMINATED, plodding subject
    pushes it high."""
    assert durations, "a candidate rhythm has no notes"
    return sum(1 for d in durations if d >= LONG_NOTE_MIN_DURATION) / len(durations)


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

    The RHYTHM gate (subject_gate_and_pick.md) runs first: a subject whose quarter+ fraction
    exceeds SUBJECT_LONG_NOTE_FRACTION_MAX is minim/quarter-dominated -- plodding -- and
    rejected. It is the single choke point every candidate (enumerated, gesture, sequence)
    reaches with its rhythm, so a gesture seed carrying its own long-note rhythm is judged
    here too (the minim leak the running archetype never plugged).
    """
    # Rhythm gate: reject plodding (minim/quarter-dominated) subjects.
    if _long_note_fraction(pattern) > SUBJECT_LONG_NOTE_FRACTION_MAX:
        return None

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

    # (g) Answer (needed by the scorer). The former stretto-compatibility gate
    # here was a no-op: it checked the head against its own copy at the head-length
    # offset, where the two never overlap, so it always passed. Full-subject
    # strettability is now a hard gate at assembly (generate_candidate_assembly),
    # and head strettability is the scored `stretto` viewpoint (objective).
    answer_degs, answer_durs = generate_answer(
        subject_degrees=list(degrees),
        subject_durations=pattern,
        answer_type="tonal",
        opening_degree=brief.opening_degree,
        subject_modulates=False,
        answer_key_path=None,
        home_key=brief.home_key,
    )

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
