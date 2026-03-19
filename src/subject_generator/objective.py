"""Kopfmotiv scoring, ranking, and pair quality assessment."""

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
from src.subject_generator.constants import (
    CHORD_TONES,
    COMPLEMENTARITY_MIN,
    STEP_PREFERENCE_MIN,
)
from src.subject_generator.harmony import (
    combined_safe_intervals,
    degree_distance,
)
from src.subject_generator.metre import (
    bar_length,
    build_onset_list,
    degree_sounding_at,
    is_strong_beat_onset,
)


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class PairQualityScore:
    """Multi-viewpoint quality assessment of a subject+CS pair."""
    solo_melody_subject: float
    solo_melody_cs: float
    pair_consonance: float
    invertibility_clean: bool
    stretto_clean_offsets: int
    sequenceable_levels: int
    fragment_yield: int
    total: float
    hard_violations: int


CANONICAL_KEYS: tuple[str, ...] = (
    "C", "G", "D", "A", "E", "F", "Bb", "Am", "Em", "Dm", "Cm",
)

# Per-genre kopfmotiv scoring weights (subject_architecture.md §18.9).
# Melodic quality gets 1/3 of total; remaining components share 2/3.
MELODIC_WEIGHT: float = 1 / 3

FUGUE_KM_WEIGHTS: dict[str, float] = {
    "stretto": 0.40 * (1 - MELODIC_WEIGHT),
    "inversion": 0.25 * (1 - MELODIC_WEIGHT),
    "fragmentation": 0.20 * (1 - MELODIC_WEIGHT),
    "sequence": 0.15 * (1 - MELODIC_WEIGHT),
    "melodic": MELODIC_WEIGHT,
}
INVENTION_KM_WEIGHTS: dict[str, float] = {
    "sequence": 0.40 * (1 - MELODIC_WEIGHT),
    "inversion": 0.25 * (1 - MELODIC_WEIGHT),
    "fragmentation": 0.20 * (1 - MELODIC_WEIGHT),
    "stretto": 0.15 * (1 - MELODIC_WEIGHT),
    "melodic": MELODIC_WEIGHT,
}


# ---------------------------------------------------------------------------
# Dataclass (imported by sg_kopfmotiv)
# ---------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class KopfmotivCandidate:
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    stretto_offset: Fraction
    score: float
    n_clean_stretto_offsets: int
    n_clean_inversion_keys: int
    n_transposable_levels: int
    fragmentation_score: int
    melodic_score: float


# ---------------------------------------------------------------------------
# Public API (alphabetical)
# ---------------------------------------------------------------------------


def score_pair_quality(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
    brief: ResolvedBrief,
    harmonic_slots: list[str],
    cell_catalogue: object,
) -> PairQualityScore:
    """Multi-viewpoint quality assessment (pair_design.md section 4).

    hard_violations counts only the hard rules from pair_rules.md that can
    be checked here.  Each check is tagged with its PR number.
    """
    from src.subject_generator.cells import (
        count_fragment_yield,
        score_pair_sequenceability,
    )
    from src.subject_generator.harmony import compute_variable_intervals
    from src.subject_generator.rhythm_enum import score_rhythmic_complementarity

    assert len(subject_degrees) > 0, "Empty subject degrees"
    assert len(cs_degrees) > 0, "Empty CS degrees"
    # Solo melodic quality
    solo_subj: float = _score_solo_melody(degrees=subject_degrees)
    solo_cs: float = _score_solo_melody(degrees=cs_degrees)
    # Pair consonance assessment
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    hard_violations: int = 0
    consonance_score: float = 0.0
    subj_onsets: list[Fraction] = build_onset_list(durations=subject_durations)
    cs_onsets: list[Fraction] = build_onset_list(durations=cs_durations)
    n_strong: int = 0
    n_consonant: int = 0
    prev_interval: int | None = None
    prev_subj_deg: int | None = None
    prev_cs_deg: int | None = None
    var_intervals: frozenset[int] = compute_variable_intervals(
        distances=brief.inversion_distances,
    )
    for i, onset in enumerate(cs_onsets):
        if not is_strong_beat_onset(onset=onset, metre=brief.metre):
            continue
        n_strong += 1
        subj_deg: int = degree_sounding_at(
            position=onset,
            onsets=subj_onsets,
            degrees=subject_degrees,
        )
        interval: int = (subj_deg - cs_degrees[i]) % 7
        if interval in safe_set:
            n_consonant += 1
        # PR-020: at Jv=-7, no fifths on strong beats
        if any(d == 7 for d in brief.inversion_distances):
            if interval == 4:
                hard_violations += 1  # PR-020
        # PR-022: variable intervals on strong beats are hard violations
        if interval in var_intervals:
            hard_violations += 1  # PR-022
        # PR-011/PR-012: no parallel fifths/octaves in similar motion
        if prev_interval is not None and prev_subj_deg is not None and prev_cs_deg is not None:
            if interval == prev_interval and interval in (0, 4):
                subj_dir: int = degree_distance(d1=prev_subj_deg, d2=subj_deg)
                cs_dir: int = degree_distance(d1=prev_cs_deg, d2=cs_degrees[i])
                if subj_dir != 0 and cs_dir != 0 and (subj_dir > 0) == (cs_dir > 0):
                    hard_violations += 1  # PR-011 or PR-012
        prev_interval = interval
        prev_subj_deg = subj_deg
        prev_cs_deg = cs_degrees[i]
    consonance_score = n_consonant / max(1, n_strong)

    # PR-025: no transposition+same rhythm (identical rhythm AND identical
    # pitch direction = pure parallel motion)
    if (
        len(subject_durations) == len(cs_durations)
        and subject_durations == cs_durations
    ):
        # Check if pitch directions are identical
        if len(subject_degrees) == len(cs_degrees) and len(subject_degrees) >= 2:
            all_same_dir: bool = all(
                (subject_degrees[j + 1] - subject_degrees[j] > 0)
                == (cs_degrees[j + 1] - cs_degrees[j] > 0)
                and (subject_degrees[j + 1] - subject_degrees[j] != 0)
                for j in range(len(subject_degrees) - 1)
                if cs_degrees[j + 1] - cs_degrees[j] != 0
            )
            if all_same_dir and any(
                subject_degrees[j + 1] != subject_degrees[j]
                for j in range(len(subject_degrees) - 1)
            ):
                hard_violations += 1  # PR-025

    # PR-026: complementarity >= COMPLEMENTARITY_MIN (0.3)
    compl: float = score_rhythmic_complementarity(
        fixed_durations=[subject_durations],
        cs_durations=cs_durations,
        zone_onset=Fraction(0),
    )
    if compl < COMPLEMENTARITY_MIN:
        hard_violations += 1  # PR-026

    # DEFERRED: PR-043 — stretto compat checked in solver, not post-hoc here
    # DEFERRED: PR-056 — invertibility checked structurally via safe_set

    # Sequenceability
    seq_levels: int = score_pair_sequenceability(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
        inversion_distances=brief.inversion_distances,
    )
    # Fragment yield
    frag_yield: int = 0
    if cell_catalogue is not None:
        frag_yield = count_fragment_yield(
            catalogue=cell_catalogue,
            subject_degrees=subject_degrees,
            cs_degrees=cs_degrees,
            subject_durations=subject_durations,
            cs_durations=cs_durations,
            harmonic_slots=harmonic_slots,
            inversion_distances=brief.inversion_distances,
            mode=brief.mode,
            metre=brief.metre,
        )
    total: float = (
        solo_subj * 0.15
        + solo_cs * 0.15
        + consonance_score * 0.3
        + (seq_levels / 5.0) * 0.2
        + min(frag_yield / 10.0, 1.0) * 0.2
    )
    return PairQualityScore(
        solo_melody_subject=solo_subj,
        solo_melody_cs=solo_cs,
        pair_consonance=consonance_score,
        invertibility_clean=(hard_violations == 0),
        stretto_clean_offsets=0,
        sequenceable_levels=seq_levels,
        fragment_yield=frag_yield,
        total=total,
        hard_violations=hard_violations,
    )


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
    """Sort candidates by per-genre weighted score (descending).

    The genre_type is used during score_kopfmotiv to compute the weighted
    total, so by the time candidates reach this function their .score
    already reflects genre-specific priorities.  Sort by score alone;
    break ties by stretto (fugue) or sequence (invention) count.
    """
    if genre_type == "fugue":
        return sorted(
            candidates,
            key=lambda c: (
                c.score,
                c.n_clean_stretto_offsets,
                c.n_clean_inversion_keys,
                c.n_transposable_levels,
                c.fragmentation_score,
            ),
            reverse=True,
        )
    return sorted(
        candidates,
        key=lambda c: (
            c.score,
            c.n_transposable_levels,
            c.n_clean_inversion_keys,
            c.n_clean_stretto_offsets,
            c.fragmentation_score,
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
    span_limit: int,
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
    km_stretto_offset: Fraction = sum(durations, Fraction(0))
    n_inv: int = count_clean_inversion_keys(
        degrees=degrees,
        durations=durations,
        stretto_offset=km_stretto_offset,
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

    # Normalise each component to [0, 1] before weighting.
    # Theoretical maxima: stretto offsets → note count; inversion keys →
    # len(CANONICAL_KEYS); transposable levels → 5; fragmentation → 1.
    max_stretto: int = max(1, len(degrees))
    norm_stretto: float = n_stretto / max_stretto
    norm_inv: float = n_inv / len(CANONICAL_KEYS)
    norm_trans: float = n_trans / 5
    norm_frag: float = float(frag)

    melodic: float = _score_melodic_quality(
        degrees=degrees,
        span_limit=span_limit,
    )

    weights: dict[str, float] = (
        FUGUE_KM_WEIGHTS if genre_type == "fugue" else INVENTION_KM_WEIGHTS
    )
    total_score: float = (
        weights["stretto"] * norm_stretto
        + weights["inversion"] * norm_inv
        + weights["fragmentation"] * norm_frag
        + weights["sequence"] * norm_trans
        + weights["melodic"] * melodic
    )

    return KopfmotivCandidate(
        degrees=degrees,
        durations=tuple(durations),
        stretto_offset=km_stretto_offset,
        score=total_score,
        n_clean_stretto_offsets=n_stretto,
        n_clean_inversion_keys=n_inv,
        n_transposable_levels=n_trans,
        fragmentation_score=frag,
        melodic_score=melodic,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _score_melodic_quality(
    degrees: tuple[int, ...],
    span_limit: int,
) -> float:
    """Score melodic interest of a degree sequence in [0, 1].

    Three components equally weighted:
    - Span: (max - min) / span_limit. Wider = more distinctive.
    - Interval variety: distinct absolute intervals / (n - 1).
    - Contour changes: direction reversals / max possible.
    """
    n: int = len(degrees)
    if n < 2:
        return 0.0

    # Span
    span: int = max(degrees) - min(degrees)
    norm_span: float = min(1.0, span / max(1, span_limit))

    # Interval variety
    intervals: set[int] = set()
    for i in range(n - 1):
        raw: int = abs(degrees[i + 1] - degrees[i])
        intervals.add(min(raw, 7 - raw))
    norm_variety: float = len(intervals) / (n - 1)

    # Contour changes
    signs: list[int] = []
    for i in range(1, n):
        diff: int = degrees[i] - degrees[i - 1]
        if diff > 0:
            signs.append(1)
        elif diff < 0:
            signs.append(-1)
    changes: int = 0
    prev_sign: int | None = None
    for s in signs:
        if prev_sign is not None and s != prev_sign:
            changes += 1
        if s != 0:
            prev_sign = s
    max_changes: int = max(1, len(signs) - 1)
    norm_contour: float = changes / max_changes

    return (norm_span + norm_variety + norm_contour) / 3


def _derive_genre_type(brief: ResolvedBrief) -> str:
    """Derive genre type from brief.stretto."""
    if brief.stretto in ("required", "expected"):
        return "fugue"
    return "invention"


def _score_solo_melody(
    degrees: list[int],
) -> float:
    """Heuristic solo melodic quality score in [0, 1]."""
    n: int = len(degrees)
    if n < 2:
        return 0.0
    steps: int = 0
    for i in range(n - 1):
        dist: int = abs(degree_distance(d1=degrees[i], d2=degrees[i + 1]))
        if dist <= 1:
            steps += 1
    step_ratio: float = steps / (n - 1)
    # Climax: unique highest degree
    max_deg: int = max(degrees)
    climax_count: int = degrees.count(max_deg)
    climax_score: float = 1.0 if climax_count == 1 else 0.5
    # Combine
    return min(1.0, step_ratio * 0.6 + climax_score * 0.4)
