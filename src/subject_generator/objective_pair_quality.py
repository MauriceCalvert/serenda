"""Pair (subject + countersubject) multi-viewpoint quality assessment.

Split out of ``objective`` (M008 module-size). ``score_pair_quality`` implements
pair_design.md section 4: it weighs solo melodic quality, strong-beat
consonance, sequenceability and fragment yield, and counts the hard rule
violations from pair_rules.md checkable here (each tagged with its PR number).
The strong-beat consonance scan lives in ``objective_pair_consonance``; the
PR-025 parallel-transposition test is a private helper here, and
``_score_solo_melody`` scores each voice in isolation.
"""

from fractions import Fraction

from common.domain import ResolvedBrief
from theory.harmony import (
    combined_safe_intervals,
    compute_variable_intervals,
    degree_distance,
)
from subject_generator.cells import (
    count_fragment_yield,
    score_pair_sequenceability,
)
from subject_generator.km_types import PairQualityScore
from subject_generator.objective_pair_consonance import (
    StrongBeatTally,
    scan_strong_beats,
)

# Total-score weights (pair_design.md section 4): solo subject, solo CS,
# consonance, sequenceability (over five levels), fragment yield (capped at ten).
_WEIGHT_SOLO_SUBJECT: float = 0.15
_WEIGHT_SOLO_CS: float = 0.15
_WEIGHT_CONSONANCE: float = 0.3
_WEIGHT_SEQUENCE: float = 0.2
_WEIGHT_FRAGMENT: float = 0.2
_SEQUENCE_LEVEL_DENOM: float = 5.0
_FRAGMENT_YIELD_DENOM: float = 10.0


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
    assert len(subject_degrees) > 0, "Empty subject degrees"
    assert len(cs_degrees) > 0, "Empty CS degrees"
    # Solo melodic quality
    solo_subj: float = _score_solo_melody(degrees=subject_degrees)
    solo_cs: float = _score_solo_melody(degrees=cs_degrees)
    # Pair consonance assessment
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    var_intervals: frozenset[int] = compute_variable_intervals(
        distances=brief.inversion_distances,
    )
    tally: StrongBeatTally = scan_strong_beats(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
        brief=brief,
        safe_set=safe_set,
        var_intervals=var_intervals,
    )
    hard_violations: int = tally.hard_violations
    consonance_score: float = tally.n_consonant / max(1, tally.n_strong)

    # PR-025: no transposition+same rhythm (identical rhythm AND identical
    # pitch direction = pure parallel motion)
    hard_violations += _parallel_transposition_violation(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
    )

    # PR-026: complementarity -- enforced structurally by the CS rhythm
    # pre-filter (sort by complementarity, take top N).  Not a hard gate
    # because with CS_MIN_NOTE_DURATION=1/8 the CS shares the subject's
    # rhythmic grid, making high complementarity structurally unachievable.
    # PR-025 already catches truly identical rhythms.

    # DEFERRED: PR-043 -- stretto compat checked in solver, not post-hoc here
    # DEFERRED: PR-056 -- invertibility checked structurally via safe_set

    # Sequenceability
    seq_levels: int = score_pair_sequenceability(
        subject_degrees=subject_degrees,
        subject_durations=subject_durations,
        cs_degrees=cs_degrees,
        cs_durations=cs_durations,
        inversion_distances=brief.inversion_distances,
        metre=brief.metre,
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
        solo_subj * _WEIGHT_SOLO_SUBJECT
        + solo_cs * _WEIGHT_SOLO_CS
        + consonance_score * _WEIGHT_CONSONANCE
        + (seq_levels / _SEQUENCE_LEVEL_DENOM) * _WEIGHT_SEQUENCE
        + min(frag_yield / _FRAGMENT_YIELD_DENOM, 1.0) * _WEIGHT_FRAGMENT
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


def _parallel_transposition_violation(
    subject_degrees: list[int],
    subject_durations: list[Fraction],
    cs_degrees: list[int],
    cs_durations: list[Fraction],
) -> int:
    """PR-025: 1 if identical rhythm AND identical pitch direction (pure parallel
    motion), else 0.  Mirrors the original inline block exactly."""
    if not (
        len(subject_durations) == len(cs_durations)
        and subject_durations == cs_durations
    ):
        return 0
    # Check if pitch directions are identical
    if not (len(subject_degrees) == len(cs_degrees) and len(subject_degrees) >= 2):
        return 0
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
        return 1  # PR-025
    return 0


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
