"""Treatment dispatch (statement / inversion / stretto) and the check_pair
aggregation over keys and treatments.

Verbatim move out of subject_checker (M008 size split): every def below is
byte-identical to its original body.
"""
from fractions import Fraction

from common.domain import (
    EntryValidityMap,
    IntervalPoint,
    ParallelFault,
    SubjectPair,
    VoiceEvent,
)
from subject_generator.subject_checker_voices import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)


def _treatment_voice_events(
    pair: SubjectPair,
    treatment: str,
    key: str,
    stretto_offset: Fraction | None,
) -> tuple[list[VoiceEvent], list[VoiceEvent]] | None:
    """The (lead, counter) voice-event pair to check for *treatment*, or None
    when the treatment is not parallel-checked. Early-return dispatch (A001):
    one branch per checkable treatment, the unchecked tail returns None."""
    if treatment == "statement":
        assert stretto_offset is None, (
            "stretto_offset must be None for statement treatment"
        )
        return (
            build_voice_events(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_LEAD_REGISTER,
            ),
            build_voice_events(
                degrees=pair.cs_degrees,
                durations=pair.cs_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_CS_REGISTER,
            ),
        )
    if treatment == "inversion":
        assert stretto_offset is None, (
            "stretto_offset must be None for inversion treatment"
        )
        anchor: int = pair.subject_degrees[0]
        inverted_degrees: list[int] = [
            ((2 * anchor - d - 1) % 7) + 1
            for d in pair.subject_degrees
        ]
        return (
            build_voice_events(
                degrees=inverted_degrees,
                durations=pair.subject_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_LEAD_REGISTER,
            ),
            build_voice_events(
                degrees=pair.cs_degrees,
                durations=pair.cs_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_CS_REGISTER,
            ),
        )
    if treatment == "stretto":
        assert stretto_offset is not None, (
            "stretto_offset must not be None for stretto treatment"
        )
        return (
            build_voice_events(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                onset_offset=Fraction(0),
                key=key,
                reference_reg=CHECKER_LEAD_REGISTER,
            ),
            build_voice_events(
                degrees=pair.subject_degrees,
                durations=pair.subject_durations,
                onset_offset=stretto_offset,
                key=key,
                reference_reg=CHECKER_CS_REGISTER,
            ),
        )
    return None


def check_treatment(
    pair: SubjectPair,
    treatment: str,
    key: str,
    stretto_offset: Fraction | None,
) -> list[ParallelFault]:
    """Check a (pair, treatment, key, stretto_offset) combination for parallel faults."""
    voices: tuple[list[VoiceEvent], list[VoiceEvent]] | None = _treatment_voice_events(
        pair=pair, treatment=treatment, key=key, stretto_offset=stretto_offset,
    )
    if voices is None:
        # Other treatments are not checked; return empty list.
        return []
    events_a, events_b = voices

    common: list[Fraction] = find_common_offsets(
        events_a=events_a,
        events_b=events_b,
    )
    if not common:
        return []

    points: list[IntervalPoint] = compute_interval_sequence(
        events_a=events_a,
        events_b=events_b,
        common_offsets=common,
    )
    return detect_parallel_faults(
        points=points,
        treatment=treatment,
        key=key,
        stretto_offset=stretto_offset,
    )


def check_pair(
    pair: SubjectPair,
    keys: list[str],
) -> EntryValidityMap:
    """Check all (treatment, key, stretto_offset) combinations for parallel faults."""
    all_faults: list[ParallelFault] = []

    for key in keys:
        for treatment in ("statement", "inversion"):
            faults: list[ParallelFault] = check_treatment(
                pair=pair,
                treatment=treatment,
                key=key,
                stretto_offset=None,
            )
            all_faults.extend(faults)

        for stretto_offset_val, _quality in pair.stretto_offsets:
            faults = check_treatment(
                pair=pair,
                treatment="stretto",
                key=key,
                stretto_offset=stretto_offset_val,
            )
            all_faults.extend(faults)

    # Deduplicate and sort.
    seen: set[tuple] = set()
    unique_faults: list[ParallelFault] = []
    for f in all_faults:
        key_tuple = (
            f.onset_from, f.onset_to, f.interval_st,
            f.treatment, f.key, f.stretto_offset,
        )
        if key_tuple not in seen:
            seen.add(key_tuple)
            unique_faults.append(f)

    sorted_faults: list[ParallelFault] = sorted(
        unique_faults,
        key=lambda f: (f.onset_from, f.treatment, f.key),
    )
    return EntryValidityMap(faults=tuple(sorted_faults))
