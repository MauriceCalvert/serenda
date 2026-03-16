"""Layer 5: verify stretto viability and inversion consonance; detect answer type."""

from fractions import Fraction

from src.answer_generator import generate_answer as _generate_answer
from src.domain import ResolvedBrief
from src.stretto_constraints import evaluate_offset as _evaluate_stretto_offset
from src.subject_generator.sg_constants import (
    CHECKER_OCTAVE,
    CHORD_TONES,
    DOMINANT_REGION,
    TONIC_REGION,
)
from src.subject_generator.sg_harmony import (
    combined_safe_intervals,
    has_consonant_pair,
    is_consonant_at_all_distances,
    semitones,
)
from src.subject_generator.sg_countersubject import has_leap_crossing as _has_leap_crossing
from src.subject_generator.sg_metre import (
    bar_length,
    duration_to_slots,
    is_strong_beat_onset,
    slots_per_bar,
)


def detect_answer_type(
    degrees: list[int],
    opening_degree: int,
) -> tuple[str, list[tuple[int, int]]]:
    """Detect whether the answer is tonal or real and return the mutation list."""
    assert opening_degree in (1, 5), (
        f"opening_degree must be 1 or 5, got {opening_degree}"
    )

    if opening_degree == 1:
        other_region: frozenset[int] = DOMINANT_REGION
        delta: int = -1
    else:
        other_region = TONIC_REGION
        delta = 1

    for k in range(len(degrees) - 1):
        d_k: int = degrees[k]
        d_next: int = degrees[k + 1]
        lo: int = min(d_k, d_next)
        hi: int = max(d_k, d_next)
        if lo <= 3 and hi >= 6 and d_k not in (4, 5) and d_next not in (4, 5):
            raise ValueError(
                "subject has leap crossing tonic-dominant boundary; regenerate"
            )

    for i, deg in enumerate(degrees):
        if deg in other_region:
            return ("tonal", [(i, delta)])

    return ("real", [])


def verify_stretto_and_inversion(
    brief: ResolvedBrief,
    degrees: list[int],
    durations: list[Fraction],
    kopfmotiv_end_idx: int,
    harmonic_slots: list[str] | None = None,
) -> bool:
    """Verify inversion consonance and stretto validity for the subject."""
    safe_set: frozenset[int] = combined_safe_intervals(
        distances=brief.inversion_distances,
    )
    bl: Fraction = bar_length(metre=brief.metre)
    spb: int = slots_per_bar(
        harmonic_rhythm=brief.harmonic_rhythm,
        metre=brief.metre,
    )

    onset: Fraction = Fraction(0)
    for deg, dur in zip(degrees, durations):
        if is_strong_beat_onset(onset=onset, metre=brief.metre):
            if harmonic_slots is not None:
                slot_idx: int = min(
                    int(onset / bl * spb),
                    len(harmonic_slots) - 1,
                )
                chord_tones: frozenset[int] = CHORD_TONES[harmonic_slots[slot_idx]]
                if not has_consonant_pair(
                    degree=deg,
                    chord_tones=chord_tones,
                    safe_set=safe_set,
                ):
                    return False
            else:
                if not is_consonant_at_all_distances(
                    degree=deg,
                    distances=brief.inversion_distances,
                ):
                    return False
        onset += dur

    if brief.stretto not in ("required", "expected"):
        return True

    midi: tuple[int, ...] = tuple(
        _degree_to_midi(degree=d, mode=brief.mode) for d in degrees
    )
    dur_slots: tuple[int, ...] = tuple(
        duration_to_slots(dur=d) for d in durations
    )
    offset_slots: int = duration_to_slots(dur=brief.stretto_offset)
    assert offset_slots > 0, (
        f"stretto_offset must produce positive slots, got {brief.stretto_offset}"
    )

    total_slots_count: int = sum(dur_slots)
    if offset_slots >= total_slots_count:
        return False

    subj_result = _evaluate_stretto_offset(
        midi=midi,
        dur_slots=dur_slots,
        offset_slots=offset_slots,
        metre=brief.metre,
    )
    if not subj_result.viable:
        return False

    if _has_leap_crossing(degrees=degrees):
        return False
    answer_type, _ = detect_answer_type(
        degrees=degrees,
        opening_degree=brief.opening_degree,
    )
    if answer_type == "tonal":
        answer_degrees, answer_durations = _generate_answer(
            subject_degrees=degrees,
            subject_durations=durations,
            answer_type=answer_type,
            opening_degree=brief.opening_degree,
            subject_modulates=brief.subject_modulates,
            answer_key_path=brief.answer_key_path,
            home_key=brief.home_key,
        )
        answer_midi: tuple[int, ...] = tuple(
            _degree_to_midi(degree=d, mode=brief.mode)
            for d in answer_degrees
        )
        ans_result = _evaluate_stretto_offset(
            midi=midi,
            dur_slots=dur_slots,
            offset_slots=offset_slots,
            metre=brief.metre,
            follower_midi=answer_midi,
        )
        if not ans_result.viable:
            return False

    return True


def _degree_to_midi(degree: int, mode: str) -> int:
    """Convert diatonic degree to MIDI pitch in checker reference register."""
    semitone: int = semitones(degree=degree, mode=mode)
    return (CHECKER_OCTAVE + 1) * 12 + semitone
