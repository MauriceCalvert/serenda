"""The BEAT onsets of a bar -- every beat, not only the strong ones.

`theory.metre.strong_beat_onsets_in_range` answers where the metrical ACCENTS fall (every
second beat of a simple metre, every dotted beat of a compound one); this answers where the
BEATS fall: every denominator unit of a simple metre (4/4 -> four quarters, 3/4 -> three,
3/8 -> three eighths), every dotted group of a compound one (6/8 -> two dotted quarters,
12/8 -> four). The leaping bass of the toccata-prelude strikes on each of them
(realizer.spun_leapbass, prelude_break_plan.md B1a: BWV 850's bass kicks once a beat).

Its own module because `theory/metre.py` sits at the M008 cap; the grouping rule is
`is_compound_metre`'s, imported rather than restated (A007).

**3/8 IS SIMPLE TRIPLE and this module is right about it** (#0476, operator ruling
2026-09-21). `output.rhythm_split` carried a private `is_compound` that read "/8 with a
numerator divisible by three" and so made a 3/8 bar ONE dotted-quarter beat where this reads
THREE eighth beats -- two beat authorities, feeding the notated-value split there and the
leaping bass's strike rate here. Settled on the notation convention: a compound numerator is
6, 9 or 12 (divisible by three AND greater than three). The corpus was asked first and cannot
settle it -- over J. S. Bach's 71 movements notated 3/8, 116,406 of 127,047 strict notes last
at most an eighth (0.916) against a true compound 6/8's 71,668 of 79,320 (0.904) -- so note
length does not distinguish the two. `rhythm_split` now takes both the beat and the grouping
from `theory.metre`, as this module does, and there is one authority.
"""
from __future__ import annotations

from fractions import Fraction

from theory.metre import bar_length, is_compound_metre

# A compound metre's beat spans this many denominator units (the dotted beat: 3 eighths).
_COMPOUND_GROUP: int = 3


def beat_onsets_in_range(*, start: Fraction, end: Fraction, metre: tuple[int, int]) -> list[Fraction]:
    """Every beat onset in [start, end), absolute whole-note units from the piece's start."""
    assert start < end, f"beat_onsets_in_range: [{start}, {end}) is not a range"
    beat: Fraction = Fraction(1, metre[1]) * (_COMPOUND_GROUP if is_compound_metre(metre=metre) else 1)
    bl: Fraction = bar_length(metre=metre)
    onset: Fraction = bl * int(start / bl)      # the first bar line at or before `start`
    out: list[Fraction] = []
    while onset < end:
        if onset >= start:
            out.append(onset)
        onset += beat
    return out
