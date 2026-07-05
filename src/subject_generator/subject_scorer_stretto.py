import logging
from fractions import Fraction

from common.domain import (
    GeneratedSubjectPair,
    IntervalPoint,
    ResolvedBrief,
    VoiceEvent,
)
from subject_generator.subject_checker import (
    CHECKER_CS_REGISTER,
    CHECKER_LEAD_REGISTER,
    build_voice_events,
    compute_interval_sequence,
    detect_parallel_faults,
    find_common_offsets,
)


_logger: logging.Logger = logging.getLogger(__name__)

# Sequenceability transposition intervals (diatonic steps).
SEQ_THIRD: int = 2
SEQ_FIFTH: int = 4


def km_stretto_offset(pair: GeneratedSubjectPair) -> Fraction:
    """Derive stretto offset from the kopfmotiv zone of a generated subject."""
    return sum(pair.subject_durations[:pair.zones.kopfmotiv_end], Fraction(0))


def pair_has_parallel_fault(
    leader_degrees: list[int],
    leader_durations: list[Fraction],
    follower_degrees: list[int],
    follower_durations: list[Fraction],
    follower_offset: Fraction,
    key: str,
    treatment: str,
    stretto_offset: Fraction | None,
) -> bool:
    """True iff leader (lead reg) vs follower (cs reg) has a parallel fault."""
    events_leader: list[VoiceEvent] = build_voice_events(
        degrees=leader_degrees,
        durations=leader_durations,
        onset_offset=Fraction(0),
        key=key,
        reference_reg=CHECKER_LEAD_REGISTER,
    )
    events_follower: list[VoiceEvent] = build_voice_events(
        degrees=follower_degrees,
        durations=follower_durations,
        onset_offset=follower_offset,
        key=key,
        reference_reg=CHECKER_CS_REGISTER,
    )
    common: list[Fraction] = find_common_offsets(
        events_a=events_leader,
        events_b=events_follower,
    )
    if not common:
        return False
    points: list[IntervalPoint] = compute_interval_sequence(
        events_a=events_leader,
        events_b=events_follower,
        common_offsets=common,
    )
    faults = detect_parallel_faults(
        points=points,
        treatment=treatment,
        key=key,
        stretto_offset=stretto_offset,
    )
    return bool(faults)


def score_stretto_viability(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Return 1.0 if Kopfmotiv passes stretto checks, else 0.0."""
    if brief.stretto == "none":
        return 1.0

    kopf_end: int = pair.zones.kopfmotiv_end
    kopf_degrees: list[int] = pair.subject_degrees[:kopf_end]
    kopf_durations: list[Fraction] = pair.subject_durations[:kopf_end]
    offset: Fraction = km_stretto_offset(pair=pair)

    # Subject vs subject stretto.
    if pair_has_parallel_fault(
        leader_degrees=kopf_degrees,
        leader_durations=kopf_durations,
        follower_degrees=kopf_degrees,
        follower_durations=kopf_durations,
        follower_offset=offset,
        key=pair.home_key,
        treatment="stretto",
        stretto_offset=offset,
    ):
        return 0.0

    # Subject vs tonal answer stretto.
    answer_kopf_degrees: list[int] = pair.answer_degrees[:kopf_end]
    answer_kopf_durations: list[Fraction] = pair.answer_durations[:kopf_end]
    if pair_has_parallel_fault(
        leader_degrees=kopf_degrees,
        leader_durations=kopf_durations,
        follower_degrees=answer_kopf_degrees,
        follower_durations=answer_kopf_durations,
        follower_offset=offset,
        key=pair.home_key,
        treatment="stretto",
        stretto_offset=offset,
    ):
        return 0.0

    return 1.0


def score_cell_sequenceability(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> float:
    """Assess whether cell A can be transposed by third and fifth without parallel faults."""
    kopf_end: int = pair.zones.kopfmotiv_end
    cell_degrees: list[int] = pair.subject_degrees[:kopf_end]
    cell_durations: list[Fraction] = pair.subject_durations[:kopf_end]

    clean_count: int = 0
    for t in (SEQ_THIRD, SEQ_FIFTH):
        transposed: list[int] = [((d - 1 + t) % 7) + 1 for d in cell_degrees]
        if not pair_has_parallel_fault(
            leader_degrees=cell_degrees,
            leader_durations=cell_durations,
            follower_degrees=transposed,
            follower_durations=cell_durations,
            follower_offset=Fraction(0),
            key=pair.home_key,
            treatment="sequence",
            stretto_offset=None,
        ):
            clean_count += 1

    if clean_count == 2:
        return 1.0
    if clean_count == 1:
        return 0.5
    return 0.0
