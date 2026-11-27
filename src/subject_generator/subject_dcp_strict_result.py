"""Publish only the two-voice devices that pass the sounding audition gate."""
from dataclasses import replace
from fractions import Fraction

from counterpoint.law_audition_counterpoint import changes_direction, recovers_leaps, varied_rhythm
from subject_generator.subject_dcp_certify import DcpCertification
from subject_generator.subject_dcp_clean_audition import CleanAudition, prepare_clean_pair
from subject_generator.subject_dcp_search import DcpSubjectResult


def _entries(audition: CleanAudition, kind: str) -> set[Fraction]:
    prefix = f"{kind} @ "
    labels = (audition.timeline.markers[i][1].partition(". ")[2] for i in audition.sections)
    return {Fraction(label.removeprefix(prefix).split()[0]) for label in labels if label.startswith(prefix)}


def strict_result(result: DcpSubjectResult) -> DcpSubjectResult | None:
    pair = result.pair
    if not (varied_rhythm(pair.cs1_durations) and changes_direction(pair.cs1_pitch_levels)
            and recovers_leaps(pair.cs1_pitch_levels)):
        return None
    audition = prepare_clean_pair(pair=pair, brief=result.brief, device=None)
    if audition is None:
        return None
    exchanges = _entries(audition, "Invertible")
    direct = _entries(audition, "Direct stretto")
    mirror = _entries(audition, "Mirror stretto")
    pair = replace(
        pair, invertible_at=tuple(value for value in pair.invertible_at if value in exchanges),
        inversion_shifts=tuple(entry for entry in pair.inversion_shifts if entry[0] in exchanges),
        stretto_offsets=tuple(entry for entry in pair.stretto_offsets if entry[0] in direct),
        inversion_stretto_offsets=tuple(entry for entry in pair.inversion_stretto_offsets if entry[0] in mirror))
    return replace(
        result, pair=pair, certification=DcpCertification.from_pair(pair),
        stretto_offsets=tuple(entry for entry in result.stretto_offsets if entry.offset in direct),
        inversion_stretto_offsets=tuple(entry for entry in result.inversion_stretto_offsets if entry.offset in mirror))
