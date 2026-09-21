# Duration convention: whole-note units; the construction works in 16th CELLS.

"""The line countersubject's RHYTHM, drawn beat by beat in conversation with the frozen subject
(sg_engaging_subjects_solution.md 4.7 item 2).

Bach's countersubject answers its subject's rhythm, it does not copy it: per beat, how many attacks it makes is
drawn from the mine's row for the subject's own attacks in that beat, which 16th slots they strike from the mine's
patterns for that many attacks, and which figure they make from the figures beats of that many attacks made. A
beat of no attack HOLDS the previous note; the first beat always strikes its downbeat, because the countersubject
enters with its subject (a rest is not constructed).

The mine is a CROTCHET-BEAT table, and since #0493 (2026-09-21) all three of its per-beat tables are: the beat,
not the metre, is what they are distributions of, so `beat_attacks`, `beat_patterns` and `figures_by_attacks`
are all taken over 4/4, 3/4 and 2/4 and over no other beat width. The buckets are taken per crotchet and the draw
reads only per-beat rows, so nothing here knows what a bar is. Any x/4 metre therefore works unchanged -- a 3/4
bar is three crotchet beats -- and the metre decides only the beat COUNT. A denominator other than 4 is a
different beat (6/8's is a dotted crotchet) and genuinely has no table; that refuses.

What the measurement settled, so it is not re-litigated here. The slot placement inside a crotchet beat is metre-
INVARIANT (3/4 vs 4/4 p = 0.20, 3/4 + 2/4 p = 0.16, stratified label permutation), so drawing a 3/4 line from the
pooled crotchet patterns is sound -- and the old 4/4-only filter on that one table was discarding 61 of Bach's
244 crotchet beats for nothing. Beat WIDTH is what is not invariant (crotchet against every other width,
p < 0.0001 on attack counts, p = 0.0086 on figures), which is why the two tables that used to pool 12/8 and 3/8
beats into a crotchet distribution no longer do. The metre difference INSIDE the crotchet class is real
(`figures_by_attacks` p = 0.0061, `beat_attacks` p = 0.0073 over 3/4 + 2/4, not the answer's doing at p = 0.12)
and is deliberately NOT keyed: 61 beats against 183 leaves the minority `beat_attacks[0]` EMPTY. So a 3/4 line's
figures and attack counts are still crotchet-pooled, and that is a measured negative, not an open question.
"""
import random
from dataclasses import dataclass
from fractions import Fraction

from counterpoint.cs_build_draw import draw_one
from counterpoint.cs_build_table import ATTACK_BUCKETS, BEAT_SLOTS, CsFigureTable

CELL: Fraction = Fraction(1, 16)
HOLD: str = "hold"
# The beat the mine records: a crotchet, i.e. a metre whose denominator is 4. Its LENGTH in grid slots is
# BEAT_SLOTS; how many fill a bar is the metre's numerator, which is the only thing a metre decides here.
_BEAT_DENOMINATOR: int = 4


@dataclass(frozen=True)
class CsBeat:
    """One beat of the countersubject: the figure its attacks make and the bar-absolute cells they strike (none
    for a hold)."""

    figure: str
    onsets: tuple[int, ...]


def subject_attack_buckets(durations: tuple[Fraction, ...], n_beats: int) -> list[int]:
    """The subject's attacks starting in each beat, bucketed as the mine buckets them."""
    counts: list[int] = [0] * n_beats
    onset: Fraction = Fraction(0)
    for duration in durations:
        cell: Fraction = onset / CELL
        assert cell.denominator == 1, f"subject onset {onset} is off the 16th grid the countersubject is built on"
        counts[int(cell) // BEAT_SLOTS] += 1
        onset += duration
    return [min(count, ATTACK_BUCKETS[-1]) for count in counts]


def draw_rhythm(*, subject_durations: tuple[Fraction, ...], metre: tuple[int, int], n_bars: int,
                table: CsFigureTable, rng: random.Random) -> list[CsBeat]:
    """One countersubject rhythm over *n_bars* against the subject's *subject_durations*."""
    assert metre[1] == _BEAT_DENOMINATOR, (
        f"the countersubject figure mine records the CROTCHET beat on the 16th grid; a {metre} frame's beat is not "
        f"a crotchet, so it has no patterns -- compose that metre in x/4, or mine its own beat first")
    n_beats: int = metre[0] * n_bars  # lawcheck: L028 beats per bar (count) times bars (count) -- one unit, a coordinate conversion
    beats: list[CsBeat] = []
    for beat, subject_bucket in enumerate(subject_attack_buckets(subject_durations, n_beats)):
        row: dict[int, int] = table.beat_attacks[subject_bucket]
        attacks: int = draw_one(rng, {k: n for k, n in row.items() if beat > 0 or k > 0})
        if attacks == 0:
            beats.append(CsBeat(figure=HOLD, onsets=()))
            continue
        # The first beat strikes its downbeat: the countersubject sounds from the subject's first onset.
        slots: tuple[int, ...] = draw_one(rng, {p: n for p, n in table.beat_patterns[attacks].items()
                                                if beat > 0 or p[0] == 0})
        figure: str = draw_one(rng, {f: n for f, n in table.figures_by_attacks[attacks].items() if f != HOLD})
        beats.append(CsBeat(figure=figure, onsets=tuple(beat * BEAT_SLOTS + slot for slot in slots)))
    return beats
