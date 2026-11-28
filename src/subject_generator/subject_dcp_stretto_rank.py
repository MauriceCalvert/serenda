"""Full-subject stretto RICHNESS scoring for the DCP subject ranking.

Pure: reads only a pair's degrees/durations through subject_stretto.
viable_stretto_offsets (no rendering -- A008/A009: the planner ranks, it never
composes per candidate). The richness SHAPE is andante's score_stretto
(0.50 count + 0.30 tightness + 0.20 quality), serenda-native -- the quality term
is the OffsetResult.quality field (consonant/total), which is serenda's explicit
[0, 1] restatement of andante's 1 - avg_dissonance/span.
"""
from fractions import Fraction

from common.domain import GeneratedSubjectPair
from counterpoint.stretto_truncate import stretto_companion
from theory.harmony_degrees import answer_pitch_levels, melodic_inversion
from subject_generator.subject_dcp_stretto import OffsetResult
from subject_generator.subject_dcp_stretto_offsets import (
    viable_inversion_stretto_offsets,
    viable_stretto_offsets,
)

# andante score_stretto weights (0.50 count + 0.30 tightness + 0.20 quality) and
# the count-saturation ceiling (andante STRETTO_OFFSET_COUNT_CEILING): count
# stops helping past 6 viable delays, so a subject cannot win on raw count alone.
_COUNT_CEILING: int = 6
_WEIGHT_COUNT: float = 0.50
_WEIGHT_TIGHTNESS: float = 0.30
_WEIGHT_QUALITY: float = 0.20


def _blend_richness(offsets: list[OffsetResult], span: Fraction) -> float:
    """The andante 50/30/20 blend over a subject's viable stretto offsets: 0.50
    count (saturating at _COUNT_CEILING), 0.30 tightness (mean 1 - offset/span,
    so a closer entry scores higher), 0.20 quality (mean consonant/total). Empty
    -> 0.0 (the subject strettos nowhere). Pure in `offsets`/`span`, so the weights
    are directly falsifiable (a broken weight or a dropped min() moves the value)."""
    if not offsets:
        return 0.0
    count: int = len(offsets)
    s_count: float = min(count / _COUNT_CEILING, 1.0)
    s_tightness: float = sum(1.0 - float(r.offset / span) for r in offsets) / count
    s_quality: float = sum(float(r.quality) for r in offsets) / count
    return (
        _WEIGHT_COUNT * s_count
        + _WEIGHT_TIGHTNESS * s_tightness
        + _WEIGHT_QUALITY * s_quality
    )


def subject_stretto_richness(pair: GeneratedSubjectPair) -> float:
    """How strettoable the FULL subject is, in [0, 1]: the andante 50/30/20 blend
    (`_blend_richness`) of viable-offset count, tightness, and quality over every
    delay at which the subject strettos viably against BOTH its delayed copy and
    its tonal answer.

    0.0 when the subject strettos at no viable delay -- the hard gate that keeps a
    non-strettoable subject from winning the rank. Count is tempered by tightness
    and quality (operator ruling: quality tempers count, prefer TIGHT) so a bland
    subject that strettos loosely everywhere cannot win on raw count -- the
    arpeggio trap."""
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    assert span > 0, (
        f"subject span must be positive to score stretto richness, got {span} "
        f"for degrees {pair.subject_degrees}; an empty subject has no stretto"
    )
    offsets: list[OffsetResult] = viable_stretto_offsets(
        subject_degrees=pair.subject_degrees,
        subject_pitch_levels=list(pair.subject_pitch_levels),
        subject_durations=pair.subject_durations,
        answer_degrees=pair.answer_degrees,
        answer_pitch_levels=answer_pitch_levels(
            subject_degrees=pair.subject_degrees,
            answer_degrees=pair.answer_degrees,
            subject_pitch_levels=pair.subject_pitch_levels,
        ),
        answer_durations=pair.answer_durations,
        metre=pair.metre,
        key=pair.home_key,
        companion=stretto_companion(pair),
        subject_alteration=pair.subject_alteration,
        answer_alteration=pair.answer_alteration,
    )
    return _blend_richness(offsets=offsets, span=span)


def inversion_stretto_offsets(pair: GeneratedSubjectPair) -> list[OffsetResult]:
    """The delays at which the subject strettos viably against its own MELODIC
    INVERSION (the mirror stretto) -- the counterpart of viable_stretto_offsets for
    an inverted follower. Pure; the melodic inversion is a transform of the subject's
    own explicit pitch levels (theory.harmony_degrees.melodic_inversion)."""
    inv_degrees, inv_levels = melodic_inversion(
        degrees=pair.subject_degrees, pitch_levels=pair.subject_pitch_levels,
        opening_degree=pair.subject_degrees[0],
    )
    return viable_inversion_stretto_offsets(
        subject_degrees=list(pair.subject_degrees),
        subject_pitch_levels=list(pair.subject_pitch_levels),
        subject_durations=list(pair.subject_durations),
        inversion_degrees=inv_degrees, inversion_pitch_levels=inv_levels,
        metre=pair.metre, key=pair.home_key,
        companion=stretto_companion(pair),
        subject_alteration=pair.subject_alteration,
    )


def subject_inversion_stretto_richness(pair: GeneratedSubjectPair) -> float:
    """How strettoable the subject is against its own MELODIC INVERSION, in [0, 1]:
    the same andante 50/30/20 blend (`_blend_richness`) `subject_stretto_richness`
    uses for the self-stretto, so the two are directly comparable. 0.0 when the
    subject strettos against its inversion at no viable delay."""
    span: Fraction = sum(pair.subject_durations, Fraction(0))
    assert span > 0, (
        f"subject span must be positive to score inversion-stretto richness, got "
        f"{span} for degrees {pair.subject_degrees}"
    )
    return _blend_richness(offsets=inversion_stretto_offsets(pair=pair), span=span)
