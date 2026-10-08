"""Rhythmic-life scoring for CS selection: rhythm variety + dovetailing.

Operator ruling 2026-07-20: rhythmic variety is as important as melodic
variety, and dovetailing -- one voice moving while the other sustains -- is
highly rewarded (it applies everywhere; changes vs past output are acceptable,
E008). These terms feed countersubject_scoring._solution_score so a
rhythmically alive, interlocking CS is preferred over the bland even-note
stream that a rhythm-blind score used to select at equal pitch variety.
"""
from fractions import Fraction

from subject_generator.subject_dcp_fixedvoice import FixedVoice

# Per consecutive duration CHANGE -- matched to the melodic distinct-consecutive
# -degree weight (_VARIETY_WEIGHT = 10) so rhythm variety counts as much as
# melodic variety. A monotone even-note stream scores 0 changes.
RHYTHM_VARIETY_WEIGHT: int = 10
# Per dovetail event (a voice attacking while the other sustains, either
# direction). Highly rewarded per the ruling: at 15 it outweighs a single
# harsh contact, so genuine interlock is preferred to a rhythmically inert line.
DOVETAIL_WEIGHT: int = 15


def count_rhythm_changes(cs_durations: list[Fraction]) -> int:
    """Consecutive duration changes -- the rhythmic analogue of the melodic
    distinct-consecutive-degree variety. A steady stream scores 0."""
    return sum(1 for a, b in zip(cs_durations, cs_durations[1:]) if a != b)


def dovetail_score(
    cs_onsets: list[Fraction],
    cs_durations: list[Fraction],
    fixed_voices: list[FixedVoice],
) -> int:
    """Bidirectional interlock with the fixed voices (the subject it plays
    against): count CS attacks landing while a fixed note sustains (the CS
    filling a held note) PLUS CS notes sustaining across a fixed attack (the CS
    holding under the subject's motion). Both are the dovetailing prized -- one
    voice sings while the other moves. cs_onsets is precomputed (shared with the
    other selection counters) to avoid recomputing the onset walk."""
    fixed_intervals: list[tuple[Fraction, Fraction]] = [
        (o, o + d)
        for fv in fixed_voices
        for o, d in zip(fv.onsets, fv.durations)
    ]
    fixed_onsets: set[Fraction] = {o for fv in fixed_voices for o in fv.onsets}
    fill: int = sum(
        1 for co in cs_onsets[1:]
        if any(so < co < se for so, se in fixed_intervals)
    )
    cs_intervals: list[tuple[Fraction, Fraction]] = [
        (o, o + d) for o, d in zip(cs_onsets, cs_durations)
    ]
    hold: int = sum(
        1 for co, ce in cs_intervals
        if any(co < fo < ce for fo in sorted(fixed_onsets))
    )
    return fill + hold
