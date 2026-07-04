"""Transform-utility counts: clean stretto/inversion/sequence and fragmentation.

Split out of ``objective`` (M008 module-size). These functions count the
diatonic transform levels/keys/offsets at which a Kopfmotiv (or a subject/answer
pair) produces no parallel faults, plus the fragmentation score. They share the
``_is_clean_pair`` parallel-fault probe and the ``CANONICAL_KEYS`` roster.
"""

from fractions import Fraction

from common.domain import IntervalPoint, VoiceEvent
from subject_generator.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)
from theory.sg_constants import (
    CHORD_TONES,
)
from theory.metre import (
    build_onset_list,
    is_strong_beat_onset,
)

CANONICAL_KEYS: tuple[str, ...] = (
    "C", "G", "D", "A", "E", "F", "Bb", "Am", "Em", "Dm", "Cm",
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
        if _is_clean_pair(
            upper_degrees=list(degrees),
            upper_durations=durations,
            lower_degrees=inverted,
            lower_durations=durations,
            treatment="inversion",
            key=key,
            stretto_offset=stretto_offset,
        ):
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
        ss_clean: bool = _is_clean_pair(
            upper_degrees=list(degrees),
            upper_durations=durations,
            lower_degrees=list(degrees),
            lower_durations=durations,
            treatment="stretto",
            key="C",
            stretto_offset=offset,
        )
        if not ss_clean:
            offset += beat_unit
            continue

        # Subject vs answer
        sa_clean: bool = _is_clean_pair(
            upper_degrees=list(degrees),
            upper_durations=durations,
            lower_degrees=list(answer_degrees),
            lower_durations=answer_durations,
            treatment="stretto",
            key="C",
            stretto_offset=offset,
        )
        if not sa_clean:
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
        if _is_clean_pair(
            upper_degrees=list(degrees),
            upper_durations=durations,
            lower_degrees=transposed,
            lower_durations=durations,
            treatment="sequence",
            key="C",
        ):
            count += 1
    return count


def _is_clean_pair(
    upper_degrees: list[int],
    upper_durations: list[Fraction],
    lower_degrees: list[int],
    lower_durations: list[Fraction],
    treatment: str,
    key: str,
    stretto_offset: Fraction | None = None,
) -> bool:
    """Return True if the two voices produce no parallel faults."""
    events_upper: list[VoiceEvent] = build_voice_events(
        degrees=upper_degrees,
        durations=upper_durations,
        onset_offset=Fraction(0),
        key=key,
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    events_lower: list[VoiceEvent] = build_voice_events(
        degrees=lower_degrees,
        durations=lower_durations,
        onset_offset=stretto_offset if stretto_offset is not None else Fraction(0),
        key=key,
        reference_reg=CHECKER_CS_REGISTER,
    )
    common: list[Fraction] = find_common_offsets(
        events_a=events_upper,
        events_b=events_lower,
    )
    if not common:
        return True
    points: list[IntervalPoint] = compute_interval_sequence(
        events_a=events_upper,
        events_b=events_lower,
        common_offsets=common,
    )
    faults = detect_parallel_faults(
        points=points,
        treatment=treatment,
        key=key,
        stretto_offset=stretto_offset,
    )
    return not faults
