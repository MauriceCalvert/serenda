import logging
from fractions import Fraction

from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_checker import pair_has_parallel_fault


_logger: logging.Logger = logging.getLogger(__name__)

# Sequenceability transposition intervals (diatonic steps).
SEQ_THIRD: int = 2
SEQ_FIFTH: int = 4


def km_stretto_offset(pair: GeneratedSubjectPair) -> Fraction:
    """Derive stretto offset from the kopfmotiv zone of a generated subject."""
    return sum(pair.subject_durations[:pair.zones.kopfmotiv_end], Fraction(0))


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
