import logging
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from theory.harmony import combined_safe_intervals
from theory.sg_constants import CHORD_TONES
from subject_generator.subject_scorer_onsets import (
    bar_length,
    degree_at_onset,
    strong_beat_onsets,
)
from subject_generator.subject_checker import pair_has_parallel_fault
from subject_generator.subject_scorer_stretto import km_stretto_offset


_logger: logging.Logger = logging.getLogger(__name__)


def score_inversion_consonance(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Fraction of strong-beat positions consonant at all inversion distances."""
    total_dur: Fraction = sum(pair.subject_durations, Fraction(0))
    strong_onsets: list[Fraction] = strong_beat_onsets(
        total_duration=total_dur,
        metre=brief.metre,
    )
    if not strong_onsets:
        return 1.0

    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )

    consonant_count: int = 0
    total_strong: int = 0
    for s_onset in strong_onsets:
        degree: int | None = degree_at_onset(
            durations=pair.subject_durations,
            degrees=pair.subject_degrees,
            onset=s_onset,
        )
        if degree is None:
            continue
        total_strong += 1
        if ((degree - 1) % 7) in safe_set:
            consonant_count += 1

    if total_strong == 0:
        return 1.0
    return consonant_count / total_strong


def _score_harmonic_clarity(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Invention harmonic clarity: fraction of strong beats on I/V chord tones."""
    total_dur: Fraction = sum(pair.subject_durations, Fraction(0))
    strong_onsets: list[Fraction] = strong_beat_onsets(
        total_duration=total_dur,
        metre=brief.metre,
    )
    if not strong_onsets:
        return 1.0

    bl: Fraction = bar_length(metre=brief.metre)
    chord_tone_count: int = 0
    total_strong: int = 0
    for s_onset in strong_onsets:
        degree: int | None = degree_at_onset(
            durations=pair.subject_durations,
            degrees=pair.subject_degrees,
            onset=s_onset,
        )
        if degree is None:
            continue
        total_strong += 1
        chord: str = _chord_at_bar(bar_idx=int(s_onset / bl), mode=brief.mode)
        if chord in CHORD_TONES and degree in CHORD_TONES[chord]:
            chord_tone_count += 1

    if total_strong == 0:
        return 1.0
    return chord_tone_count / total_strong


def _chord_at_bar(bar_idx: int, mode: str) -> str:
    """Default harmonic annotation: I/i for the first bar, V/v thereafter."""
    if bar_idx == 0:
        return "I" if mode == "major" else "i"
    return "V" if mode == "major" else "v"


def _score_tonal_answer_fugue(pair: GeneratedSubjectPair) -> float:
    """Fugue tonal-answer compatibility: kopfmotiv vs answer-kopfmotiv stretto."""
    kopf_end: int = pair.zones.kopfmotiv_end
    offset: Fraction = km_stretto_offset(pair=pair)
    has_fault: bool = pair_has_parallel_fault(
        leader_degrees=pair.subject_degrees[:kopf_end],
        leader_durations=pair.subject_durations[:kopf_end],
        follower_degrees=pair.answer_degrees[:kopf_end],
        follower_durations=pair.answer_durations[:kopf_end],
        follower_offset=offset,
        key=pair.home_key,
        treatment="stretto",
        stretto_offset=offset,
    )
    return 0.0 if has_fault else 1.0


def score_tonal_answer_compat(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    genre_type: str,
) -> float:
    """Score tonal answer compatibility (fugue) or harmonic clarity (invention)."""
    if genre_type == "fugue":
        return _score_tonal_answer_fugue(pair=pair)
    return _score_harmonic_clarity(pair=pair, brief=brief)
