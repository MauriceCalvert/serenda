"""Which bars a phrase breath FREES for fill 1's carry (figure_memory.md S3.2, the BR design's S4.4).

Across a PHRASE BREATH (stage BR) every bar whose downbeat lies in the breath's (P, barline] is a FREE entry: LINE
prices none of those barlines, neither the one into a landing bar (its approach and landing no longer sound the raw
figures the price reads) nor the one after the release.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction

from common.domain_breath import PhraseBreath


def free_bars(*, breaths: Sequence[PhraseBreath], bar_length: Fraction) -> frozenset[int]:
    """The bars whose downbeat lies in a breath's (P, barline] (the BR design's S4.4, critique 2 build m1): RA's
    entry-after-breath licence, "a resting hand repositions free" -- the approach and the landing no longer sound the
    raw figures the barline's price reads, and the bar after the release follows a silence."""
    return frozenset(bar for b in breaths for bar in range(int(b.approach // bar_length) + 2,
                                                           int(b.barline // bar_length) + 2)
                     if b.approach < (bar - 1) * bar_length <= b.barline)
