"""Exhaustive Kopfmotiv search for the subject generator pipeline."""

import itertools
import logging
import random
from fractions import Fraction

from src.answer_generator import generate_answer
from src.domain import IntervalPoint, ResolvedBrief, VoiceEvent
from src.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)
from src.subject_generator.sg_constants import (
    CHORD_TONES,
    KOPFMOTIV_EXHAUST_LIMIT,
    KOPFMOTIV_SPAN_FUGUE,
    KOPFMOTIV_SPAN_INV,
    KOPFMOTIV_TOP_K,
)
from src.subject_generator.sg_harmony import (
    combined_safe_intervals,
    semitones,
)
from src.subject_generator.sg_objective import (
    KopfmotivCandidate,
    rank_candidates,
    score_kopfmotiv,
)
from src.subject_generator.sg_rhythm_enum import classify_beats
from src.subject_generator.sg_zones import chord_at_onset


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def search_kopfmotiv(
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    rhythm_patterns: list[list[Fraction]],
    rng: random.Random,
) -> list[KopfmotivCandidate]:
    """Return top-K Kopfmotiv candidates ranked by transform utility."""
    assert len(rhythm_patterns) > 0, "No rhythm patterns for Kopfmotiv zone"

    note_counts: set[int] = {len(p) for p in rhythm_patterns}
    span_limit: int = (
        KOPFMOTIV_SPAN_FUGUE
        if brief.stretto in ("required", "expected")
        else KOPFMOTIV_SPAN_INV
    )

    all_candidates: list[KopfmotivCandidate] = []

    for n_notes in sorted(note_counts):
        patterns_for_n: list[list[Fraction]] = [
            p for p in rhythm_patterns if len(p) == n_notes
        ]
        search_space: int = 7 ** n_notes

        if search_space <= KOPFMOTIV_EXHAUST_LIMIT:
            sequences: list[tuple[int, ...]] = [
                seq for seq in itertools.product(range(1, 8), repeat=n_notes)
            ]
        else:
            _logger.warning(
                "Kopfmotiv search space %d exceeds limit %d for N=%d; "
                "falling back to random sampling",
                search_space,
                KOPFMOTIV_EXHAUST_LIMIT,
                n_notes,
            )
            sequences = [
                tuple(rng.randint(1, 7) for _ in range(n_notes))
                for _ in range(KOPFMOTIV_EXHAUST_LIMIT)
            ]

        for seq in sequences:
            candidate: KopfmotivCandidate | None = _evaluate_candidate(
                degrees=seq,
                brief=brief,
                harmonic_slots=harmonic_slots,
                patterns=patterns_for_n,
                span_limit=span_limit,
            )
            if candidate is not None:
                all_candidates.append(candidate)

    genre_type: str = (
        "fugue"
        if brief.stretto in ("required", "expected")
        else "invention"
    )
    ranked: list[KopfmotivCandidate] = rank_candidates(
        candidates=all_candidates,
        genre_type=genre_type,
    )

    # Tie-break: shuffle equal-score candidates
    if len(ranked) > KOPFMOTIV_TOP_K:
        cutoff_score: float = ranked[KOPFMOTIV_TOP_K - 1].score
        equal_start: int = 0
        equal_end: int = len(ranked)
        for i, c in enumerate(ranked):
            if c.score == cutoff_score and equal_start == 0 and i > 0:
                if ranked[i - 1].score != cutoff_score:
                    equal_start = i
            if c.score < cutoff_score:
                equal_end = i
                break
        if equal_start < equal_end:
            tie_group: list[KopfmotivCandidate] = ranked[equal_start:equal_end]
            rng.shuffle(tie_group)
            ranked[equal_start:equal_end] = tie_group

    return ranked[:KOPFMOTIV_TOP_K]


# ---------------------------------------------------------------------------
# Private helpers (alphabetical)
# ---------------------------------------------------------------------------


def _check_contour(
    degrees: tuple[int, ...],
    contour: str,
) -> bool:
    """Return True if the degree sequence matches the required contour."""
    if contour == "mixed":
        return True
    n: int = len(degrees)
    if n < 2:
        return True

    if contour == "arch":
        for p in range(1, n - 1):
            ok: bool = True
            for i in range(p):
                if degrees[i + 1] < degrees[i]:
                    ok = False
                    break
            if not ok:
                continue
            for i in range(p, n - 1):
                if degrees[i + 1] > degrees[i]:
                    ok = False
                    break
            if ok:
                return True
        return False

    if contour == "descending":
        if degrees[0] > degrees[-1]:
            return True
        if degrees[0] == degrees[-1]:
            return any(d > degrees[0] for d in degrees[1:-1])
        return False

    if contour == "ascending":
        if degrees[-1] > degrees[0]:
            return True
        if degrees[0] == degrees[-1]:
            return any(d < degrees[0] for d in degrees[1:-1])
        return False

    assert False, f"Unknown contour {contour!r}"


def _check_direction_change(
    degrees: tuple[int, ...],
) -> bool:
    """Return True if the sequence has at least one direction reversal."""
    signs: list[int] = []
    for i in range(1, len(degrees)):
        diff: int = degrees[i] - degrees[i - 1]
        if diff > 0:
            signs.append(1)
        elif diff < 0:
            signs.append(-1)
    if not signs:
        return False
    first_nonzero: int | None = None
    for s in signs:
        if s != 0:
            if first_nonzero is None:
                first_nonzero = s
            elif s != first_nonzero:
                return True
    return False


def _check_interval_vocabulary(
    degrees: tuple[int, ...],
    brief: ResolvedBrief,
) -> bool:
    """Return True if degree sequence conforms to interval vocabulary."""
    n: int = len(degrees)
    if n < 2:
        return True

    stepwise_count: int = 0
    for i in range(n - 1):
        raw_dist: int = abs(degrees[i + 1] - degrees[i])
        wrap_dist: int = min(raw_dist, 7 - raw_dist)
        if wrap_dist <= 1:
            stepwise_count += 1

        st_a: int = semitones(degree=degrees[i], mode=brief.mode)
        st_b: int = semitones(degree=degrees[i + 1], mode=brief.mode)
        semitone_dist: int = abs(st_b - st_a)
        if semitone_dist > brief.interval_vocabulary.max_leap_semitones:
            return False

    total_moves: int = n - 1
    step_fraction: float = stepwise_count / total_moves
    if step_fraction < brief.interval_vocabulary.step_bias - 0.15:
        return False

    return True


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
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    patterns: list[list[Fraction]],
    span_limit: int,
) -> KopfmotivCandidate | None:
    """Apply all hard filters; if passed, score and return candidate."""
    # (a) Opening degree
    if degrees[0] != brief.opening_degree:
        return None

    # (b) Span check
    min_deg: int = min(degrees)
    max_deg: int = max(degrees)
    span_st: int = semitones(degree=max_deg, mode=brief.mode) - semitones(
        degree=min_deg, mode=brief.mode
    )
    if span_st > span_limit:
        return None

    # (c) Direction change
    if not _check_direction_change(degrees=degrees):
        return None

    # (d) Closing degree
    if brief.mode == "major":
        closing_set: frozenset[int] = CHORD_TONES["I"] | CHORD_TONES["V"]
    else:
        closing_set = CHORD_TONES["i"] | CHORD_TONES["v"]
    if degrees[-1] not in closing_set:
        return None

    # (e) Strong-beat chord membership
    for pattern in patterns:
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
    for pattern in patterns:
        strong_indices, _ = classify_beats(
            durations=pattern,
            zone_onset=Fraction(0),
            metre=brief.metre,
        )
        for k in strong_indices:
            if ((degrees[k] - 1) % 7) not in safe_set:
                return None

    # (g) Stretto compatibility
    if brief.stretto != "none":
        durations_for_stretto: list[Fraction] = patterns[0]
        answer_degs, answer_durs = generate_answer(
            subject_degrees=list(degrees),
            subject_durations=durations_for_stretto,
            answer_type="tonal",
            opening_degree=brief.opening_degree,
            subject_modulates=False,
            answer_key_path=None,
            home_key=brief.home_key,
        )
        if not _check_stretto_at_offset(
            degrees=degrees,
            durations=durations_for_stretto,
            answer_degrees=tuple(answer_degs),
            answer_durations=answer_durs,
            offset=brief.stretto_offset,
        ):
            return None
    else:
        durations_for_stretto = patterns[0]
        answer_degs, answer_durs = generate_answer(
            subject_degrees=list(degrees),
            subject_durations=durations_for_stretto,
            answer_type="tonal",
            opening_degree=brief.opening_degree,
            subject_modulates=False,
            answer_key_path=None,
            home_key=brief.home_key,
        )

    # (i) Interval vocabulary
    if not _check_interval_vocabulary(degrees=degrees, brief=brief):
        return None

    # (j) Contour
    contour: str = getattr(brief.interval_vocabulary, "contour", "mixed") if hasattr(brief.interval_vocabulary, "contour") else "mixed"
    # IntervalVocabulary doesn't have contour; it's on the brief or defaults to mixed
    # Check if brief has a contour attribute
    brief_contour: str = "mixed"
    if hasattr(brief, "contour"):
        brief_contour = brief.contour
    if not _check_contour(degrees=degrees, contour=brief_contour):
        return None

    # Score
    return score_kopfmotiv(
        degrees=degrees,
        brief=brief,
        harmonic_slots=harmonic_slots,
        durations=durations_for_stretto,
        answer_degrees=tuple(answer_degs),
        answer_durations=answer_durs,
    )
