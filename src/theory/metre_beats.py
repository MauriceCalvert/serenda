"""The BEAT onsets of a bar -- every beat, not only the strong ones.

`theory.metre.strong_beat_onsets_in_range` answers where the metrical ACCENTS fall (the
onsets `is_strong_beat_onset` calls strong: the head of each group, the downbeat alone of an odd
simple bar such as 3/4 or 3/8); this answers where the
BEATS fall: every denominator unit of a simple metre (4/4 -> four quarters, 3/4 -> three,
3/8 -> three eighths), every dotted group of a compound one (6/8 -> two dotted quarters,
12/8 -> four). The leaping bass of the praeludium strikes on each of them (realizer.spun_leapbass,
prelude_break_plan.md B1a: BWV 850's bass kicks once a beat), on a 6/8 praeludium; every other praeludium's bass
is the drawn Bach bar (design C), which does not read the beats.

`is_beat_onset` asks the same question of ONE onset: is it a beat? The checker's beat-octave
walk and the seats that price the class (W4, `docs/Tier4_Specs/fingerprints_w4_octaves.md`)
read their beats here, so the rule and its prices share one beat model.

The beat's first SUBDIVISION (`subdivision_length`: half a simple beat, a third of a compound one
-- an eighth in 4/4, 3/4, 6/8, 9/8 and 12/8, a sixteenth in 3/8, a quarter in 2/2) is the second
grid the metric-parallel walk samples (`checker.piece_checker_beat_octaves`, kind
`metric_parallels`, `docs/Tier4_Specs/metric_parallels.md`). Both grids are one walk,
`grid_onsets_in_range`, phased on the bar lines and stepped by a length that must tile the bar;
`beat_onsets_in_range` is that walk stepped by the beat. ("Subdivision", never "section":
vocabulary.md reserves the section for the rhetorical division.)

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

from common.ticks import Ticks, of_ticks, time_ticks
from theory.metre import bar_length, beat_length, is_compound_metre, is_strong_beat_onset


def subdivision_length(*, metre: tuple[int, int]) -> Ticks:
    """The beat's FIRST SUBDIVISION in whole-note units. A compound beat is a dotted unit, three of
    the metre's denominator units (`theory.metre.beat_length`), so its first subdivision is that
    denominator unit. A simple beat IS the denominator unit, and its first subdivision is its half:
    the binary division of a simple beat, which `theory.metre` does not state and this does (a
    delegated ruling of 2026-09-25, docs/Tier4_Specs/metric_parallels.md S1.1). 3/8 is simple
    (#0476): its eighth beat subdivides into sixteenths."""
    if is_compound_metre(metre=metre):
        return Ticks(1, metre[1])
    return beat_length(metre=metre) / 2  # lawcheck: L028 the binary division of a simple beat (metric_parallels.md S1.1): one time halved, one unit, no clock


def grid_onsets_in_range(*, start: Ticks | Fraction, end: Ticks | Fraction, metre: tuple[int, int],
                         step: Ticks | Fraction) -> list[Ticks]:
    """Every onset of the grid spaced by *step* in [start, end), absolute whole-note units from the
    piece's start and phased on its bar lines. *step* must tile the bar: a grid that did not would
    drift off the bar lines it is phased on. Walked on raw ticks: the points are a `range`."""
    assert start < end, f"grid_onsets_in_range: [{start}, {end}) is not a range"
    bl: int = bar_length(metre=metre).ticks
    lo, hi, by = time_ticks(start), time_ticks(end), time_ticks(step)
    assert by > 0 and bl % by == 0, (
        f"grid_onsets_in_range: step {step} does not tile the {metre[0]}/{metre[1]} bar ({bar_length(metre=metre)}) "
        f"-- pass a whole-number division of the bar (the beat, or `subdivision_length`)")
    first: int = bl * (lo // bl)        # the first bar line at or before `start` (a floor, so a
                                        # negative start is phased too, never truncated)
    return [of_ticks(t) for t in range(first, hi, by) if t >= lo]


def beat_onsets_in_range(*, start: Ticks | Fraction, end: Ticks | Fraction, metre: tuple[int, int]) -> list[Ticks]:
    """Every beat onset in [start, end), absolute whole-note units from the piece's start: the
    grid stepped by the beat, which always tiles the bar (every bar is a whole number of beats)."""
    return grid_onsets_in_range(start=start, end=end, metre=metre, step=beat_length(metre=metre))


def is_beat_onset(*, onset: Ticks | Fraction, metre: tuple[int, int]) -> bool:
    """True when *onset* (absolute whole-note units from the piece's bar-1 downbeat) falls on a
    beat of *metre* -- exactly the onsets `beat_onsets_in_range` yields. No bar-relative step is
    needed: every bar is a whole number of beats, so a beat of the piece is a beat of its bar."""
    return time_ticks(onset) % beat_length(metre=metre).ticks == 0


def next_strong_beat_onset(onset: Ticks | Fraction, metre: tuple[int, int]) -> Ticks:
    """The first metrical strong beat strictly AFTER *onset*: the accent by which a dissonance
    held into a strong beat must be gone -- a suspension resolves before the next accent, which
    Bach does in all 53 of the inventions' and duetti's two-voice suspensions
    (`data/mined/{inventions,duetti}/held_dissonance.yaml`).

    Read off `is_strong_beat_onset`, the one statement of where the accents fall, walking the
    metre's own beat unit, so a compound or odd bar answers exactly as that predicate does.
    Every downbeat is strong, so the walk ends within one bar."""
    unit: Ticks = Ticks(1, metre[1])
    t: Ticks = (onset // unit + 1) * unit
    while not is_strong_beat_onset(t, metre):
        t += unit
    return t
