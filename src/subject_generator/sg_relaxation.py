"""Constraint relaxation protocol for the subject generator."""

from dataclasses import replace
from fractions import Fraction

from src.domain import ResolvedBrief
from src.subject_generator.sg_constants import (
    HARMONIC_RHYTHM_ORDER,
    MAX_RELAXATION_STEPS,
)


def apply_relaxation(
    brief: ResolvedBrief,
    step: int,
) -> ResolvedBrief:
    """Apply relaxation step and return a modified ResolvedBrief."""
    if step >= MAX_RELAXATION_STEPS:
        raise RuntimeError(
            f"Relaxation step {step} >= MAX_RELAXATION_STEPS "
            f"({MAX_RELAXATION_STEPS}); all relaxation options exhausted"
        )

    if step == 0:
        assert brief.harmonic_rhythm in HARMONIC_RHYTHM_ORDER, (
            f"Unknown harmonic_rhythm {brief.harmonic_rhythm!r}; "
            f"expected one of {HARMONIC_RHYTHM_ORDER}"
        )
        idx: int = HARMONIC_RHYTHM_ORDER.index(brief.harmonic_rhythm)
        if idx >= len(HARMONIC_RHYTHM_ORDER) - 1:
            return apply_relaxation(brief=brief, step=1)
        new_hr: str = HARMONIC_RHYTHM_ORDER[idx + 1]
        return replace(brief, harmonic_rhythm=new_hr)

    if step == 1:
        new_max: int = brief.subject_length_bars[1] + 1
        return replace(
            brief,
            subject_length_bars=(brief.subject_length_bars[0], new_max),
        )

    # step == 2: increase stretto_offset by one beat.
    beat_unit: Fraction = Fraction(1, brief.metre[1])
    new_offset: Fraction = brief.stretto_offset + beat_unit
    return replace(
        brief,
        stretto_offset=new_offset,
        kopfmotiv_length=new_offset,
    )
