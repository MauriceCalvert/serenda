"""The BEAT onsets of a bar -- every beat, not only the strong ones.

`theory.metre.strong_beat_onsets_in_range` answers where the metrical ACCENTS fall (the
onsets `is_strong_beat_onset` calls strong: the head of each group, the downbeat alone of an odd
simple bar such as 3/4 or 3/8); this answers where the
BEATS fall: every denominator unit of a simple metre (4/4 -> four quarters, 3/4 -> three,
3/8 -> three eighths), every dotted group of a compound one (6/8 -> two dotted quarters,
12/8 -> four). The leaping bass of the toccata-prelude strikes on each of them
(realizer.spun_leapbass, prelude_break_plan.md B1a: BWV 850's bass kicks once a beat).

`is_beat_onset` asks the same question of ONE onset: is it a beat? The checker's beat-octave
walk and the seats that price the class (W4, `docs/Tier4_Specs/fingerprints_w4_octaves.md`)
read their beats here, so the rule and its prices share one beat model.

The beat itself is `theory.metre.beat_length`, the one beat authority since #0476, imported
rather than restated (A007). Its own module because `theory/metre.py` is a grandfathered
module past the M008 cap (93 statements); it is not grown.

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

from theory.metre import bar_length, beat_length, is_strong_beat_onset


def beat_onsets_in_range(*, start: Fraction, end: Fraction, metre: tuple[int, int]) -> list[Fraction]:
    """Every beat onset in [start, end), absolute whole-note units from the piece's start."""
    assert start < end, f"beat_onsets_in_range: [{start}, {end}) is not a range"
    beat: Fraction = beat_length(metre=metre)
    bl: Fraction = bar_length(metre=metre)
    onset: Fraction = bl * int(start / bl)      # the first bar line at or before `start`
    out: list[Fraction] = []
    while onset < end:
        if onset >= start:
            out.append(onset)
        onset += beat
    return out


def is_beat_onset(*, onset: Fraction, metre: tuple[int, int]) -> bool:
    """True when *onset* (absolute whole-note units from the piece's bar-1 downbeat) falls on a
    beat of *metre* -- exactly the onsets `beat_onsets_in_range` yields. No bar-relative step is
    needed: every bar is a whole number of beats, so a beat of the piece is a beat of its bar."""
    return onset % beat_length(metre=metre) == 0


def next_strong_beat_onset(onset: Fraction, metre: tuple[int, int]) -> Fraction:
    """The first metrical strong beat strictly AFTER *onset*: the accent by which a dissonance
    held into a strong beat must be gone -- a suspension resolves before the next accent, which
    Bach does in all 53 of the inventions' and duetti's two-voice suspensions
    (`data/mined/{inventions,duetti}/held_dissonance.yaml`).

    Read off `is_strong_beat_onset`, the one statement of where the accents fall, walking the
    metre's own beat unit, so a compound or odd bar answers exactly as that predicate does.
    Every downbeat is strong, so the walk ends within one bar."""
    unit: Fraction = Fraction(1, metre[1])
    t: Fraction = (onset // unit + 1) * unit
    while not is_strong_beat_onset(t, metre):
        t += unit
    return t
