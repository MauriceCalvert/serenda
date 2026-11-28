"""Keep a certified pair only when its first countersubject has real shape.

The generator is the judge of the devices: the offsets and exchanges it certified stay as certified. A second,
stricter audition used to prune them (it dropped 22% of the pairs and half the mirror strettos) and so disagreed
with the generator about what its own pair can do; it no longer does."""
from counterpoint.law_audition_counterpoint import changes_direction, recovers_leaps, varied_rhythm
from subject_generator.subject_dcp_search import DcpSubjectResult


def strict_result(result: DcpSubjectResult) -> DcpSubjectResult | None:
    pair = result.pair
    shaped = (varied_rhythm(pair.cs1_durations) and changes_direction(pair.cs1_pitch_levels)
              and recovers_leaps(pair.cs1_pitch_levels))
    return result if shaped else None
