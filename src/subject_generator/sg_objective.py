"""Kopfmotiv scoring and ranking for the subject generator pipeline."""

import dataclasses
from fractions import Fraction

from src.domain import IntervalPoint, ResolvedBrief, VoiceEvent
from src.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)
from src.subject_generator.sg_constants import CHORD_TONES
from src.subject_generator.sg_metre import (
    bar_length,
    build_onset_list,
    is_strong_beat_onset,
)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

CANONICAL_KEYS: tuple[str, ...] = (
    "C", "G", "D", "A", "E", "F", "Bb", "Am", "Em", "Dm", "Cm",
)

FUGUE_KM_WEIGHTS: tuple[float, ...] = (0.35, 0.25, 0.15, 0.10, 0.15)
# stretto_offsets, inversion_keys, transposable_levels, rhythm_variety, fragmentation

INVENTION_KM_WEIGHTS: tuple[float, ...] = (0.30, 0.25, 0.15, 0.15, 0.15)
# transposable_levels, inversion_keys, rhythm_variety, stretto_offsets, fragmentation


# ---------------------------------------------------------------------------
# Dataclass (imported by sg_kopfmotiv)
# ---------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class KopfmotivCandidate:
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    score: float
    n_clean_stretto_offsets: int
    n_clean_inversion_keys: int
    n_transposable_levels: int
    n_distinct_durations: int
    fragmentation_score: int


# ---------------------------------------------------------------------------
# Public API (alphabetical)
# ---------------------------------------------------------------------------


def compute_fragmentation_score(
    degrees: tuple[int, ...],
    durations: list[Fraction],
    mode: str,
    metre: tuple[int, int],
) -> int:
    """Return 1 if at least one valid internal split exists, 0 otherwise."""
    n: int = len(degrees)
    if n < 2:
        return 0
    onsets: list[Fraction] = build_onset_list(durations=durations)
    tonic_chord: str = "I" if mode == "major" else "i"
    chord_tones: frozenset[int] = CHORD_TONES[tonic_chord]

    for split in range(1, n):
        left_degs: tuple[int, ...] = degrees[:split]
        left_onsets: list[Fraction] = onsets[:split]
        right_degs: tuple[int, ...] = degrees[split:]
        right_onsets: list[Fraction] = onsets[split:]

        left_has_strong_ct: bool = any(
            d in chord_tones and is_strong_beat_onset(onset=o, metre=metre)
            for d, o in zip(left_degs, left_onsets)
        )
        right_has_strong_ct: bool = any(
            d in chord_tones and is_strong_beat_onset(onset=o, metre=metre)
            for d, o in zip(right_degs, right_onsets)
        )
        if not left_has_strong_ct or not right_has_strong_ct:
            continue

        last_left: int = left_degs[-1]
        first_right: int = right_degs[0]
        step_dist: int = abs(((last_left - first_right + 3) % 7) - 3)
        if step_dist <= 1:
            return 1
    return 0


def count_clean_inversion_keys(
    degrees: tuple[int, ...],
    durations: list[Fraction],
    stretto_offset: Fraction,
    metre: tuple[int, int],
) -> int:
    """Count canonical keys where inverted Kopfmotiv has no parallel faults at stretto."""
    anchor: int = degrees[0]
    inverted: list[int] = [
        ((2 * anchor - d - 1) % 7) + 1
        for d in degrees
    ]
    count: int = 0
    for key in CANONICAL_KEYS:
        events_orig: list[VoiceEvent] = build_voice_events(
            degrees=list(degrees),
            durations=durations,
            onset_offset=Fraction(0),
            key=key,
            reference_reg=CHECKER_LEAD_REGISTER,
        )
        events_inv: list[VoiceEvent] = build_voice_events(
            degrees=inverted,
            durations=durations,
            onset_offset=stretto_offset,
            key=key,
            reference_reg=CHECKER_CS_REGISTER,
        )
        common: list[Fraction] = find_common_offsets(
            events_a=events_orig,
            events_b=events_inv,
        )
        if not common:
            count += 1
            continue
        points: list[IntervalPoint] = compute_interval_sequence(
            events_a=events_orig,
            events_b=events_inv,
            common_offsets=common,
        )
        faults = detect_parallel_faults(
            points=points,
            treatment="inversion",
            key=key,
            stretto_offset=stretto_offset,
        )
        if not faults:
            count += 1
    return count


def count_clean_stretto_offsets(
    degrees: tuple[int, ...],
    durations: list[Fraction],
    answer_degrees: tuple[int, ...],
    answer_durations: list[Fraction],
    metre: tuple[int, int],
) -> int:
    """Count beat offsets where subject-vs-subject AND subject-vs-answer are fault-free."""
    beat_unit: Fraction = Fraction(1, metre[1])
    total_dur: Fraction = sum(durations, Fraction(0))
    count: int = 0
    offset: Fraction = beat_unit

    while offset < total_dur:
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
            faults_ss = detect_parallel_faults(
                points=points,
                treatment="stretto",
                key="C",
                stretto_offset=offset,
            )
            if faults_ss:
                offset += beat_unit
                continue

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
            faults_sa = detect_parallel_faults(
                points=points_ans,
                treatment="stretto",
                key="C",
                stretto_offset=offset,
            )
            if faults_sa:
                offset += beat_unit
                continue

        count += 1
        offset += beat_unit
    return count


def count_transposable_levels(
    degrees: tuple[int, ...],
    durations: list[Fraction],
    metre: tuple[int, int],
) -> int:
    """Count diatonic transposition levels (2nd-5th) producing no parallel faults."""
    count: int = 0
    for level in (2, 3, 4, 5):
        transposed: list[int] = [((d - 1 + level) % 7) + 1 for d in degrees]
        events_orig: list[VoiceEvent] = build_voice_events(
            degrees=list(degrees),
            durations=durations,
            onset_offset=Fraction(0),
            key="C",
            reference_reg=CHECKER_LEAD_REGISTER,
        )
        events_trans: list[VoiceEvent] = build_voice_events(
            degrees=transposed,
            durations=durations,
            onset_offset=Fraction(0),
            key="C",
            reference_reg=CHECKER_CS_REGISTER,
        )
        common: list[Fraction] = find_common_offsets(
            events_a=events_orig,
            events_b=events_trans,
        )
        if not common:
            count += 1
            continue
        points: list[IntervalPoint] = compute_interval_sequence(
            events_a=events_orig,
            events_b=events_trans,
            common_offsets=common,
        )
        faults = detect_parallel_faults(
            points=points,
            treatment="sequence",
            key="C",
            stretto_offset=None,
        )
        if not faults:
            count += 1
    return count


def rank_candidates(
    candidates: list[KopfmotivCandidate],
    genre_type: str,
) -> list[KopfmotivCandidate]:
    """Sort candidates by per-genre priority (descending)."""
    if genre_type == "fugue":
        return sorted(
            candidates,
            key=lambda c: (
                c.n_clean_stretto_offsets,
                c.n_clean_inversion_keys,
                c.n_transposable_levels,
                c.n_distinct_durations,
                c.fragmentation_score,
                c.score,
            ),
            reverse=True,
        )
    return sorted(
        candidates,
        key=lambda c: (
            c.n_transposable_levels,
            c.n_clean_inversion_keys,
            c.n_distinct_durations,
            c.fragmentation_score,
            c.n_clean_stretto_offsets,
            c.score,
        ),
        reverse=True,
    )


def score_kopfmotiv(
    degrees: tuple[int, ...],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    durations: list[Fraction],
    answer_degrees: tuple[int, ...],
    answer_durations: list[Fraction],
) -> KopfmotivCandidate:
    """Compute the full transform-utility score for a Kopfmotiv candidate."""
    genre_type: str = _derive_genre_type(brief=brief)

    n_stretto: int = count_clean_stretto_offsets(
        degrees=degrees,
        durations=durations,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        metre=brief.metre,
    )
    n_inv: int = count_clean_inversion_keys(
        degrees=degrees,
        durations=durations,
        stretto_offset=brief.stretto_offset,
        metre=brief.metre,
    )
    n_trans: int = count_transposable_levels(
        degrees=degrees,
        durations=durations,
        metre=brief.metre,
    )
    frag: int = compute_fragmentation_score(
        degrees=degrees,
        durations=durations,
        mode=brief.mode,
        metre=brief.metre,
    )

    # Normalise
    beat_unit: Fraction = Fraction(1, brief.metre[1])
    total_dur: Fraction = sum(durations, Fraction(0))
    max_offsets: int = max(1, int(total_dur / beat_unit) - 1)
    n_distinct: int = len(set(durations))

    norm_stretto: float = n_stretto / max_offsets
    norm_inv: float = n_inv / len(CANONICAL_KEYS)
    norm_trans: float = n_trans / 4
    norm_rhythm: float = min(n_distinct - 1, 2) / 2
    norm_frag: float = float(frag)

    if genre_type == "fugue":
        weights: tuple[float, ...] = FUGUE_KM_WEIGHTS
        components: tuple[float, ...] = (norm_stretto, norm_inv, norm_trans, norm_rhythm, norm_frag)
    else:
        weights = INVENTION_KM_WEIGHTS
        components = (norm_trans, norm_inv, norm_rhythm, norm_stretto, norm_frag)

    total_score: float = sum(w * c for w, c in zip(weights, components))

    return KopfmotivCandidate(
        degrees=degrees,
        durations=tuple(durations),
        score=total_score,
        n_clean_stretto_offsets=n_stretto,
        n_clean_inversion_keys=n_inv,
        n_transposable_levels=n_trans,
        n_distinct_durations=n_distinct,
        fragmentation_score=frag,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _derive_genre_type(brief: ResolvedBrief) -> str:
    """Derive genre type from brief.stretto."""
    if brief.stretto in ("required", "expected"):
        return "fugue"
    return "invention"
