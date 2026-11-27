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

THE CLOSE (operator ruling 2026-09-30, countersubject_close.md): the countersubject strikes its
last note WITH the subject's last note and holds it to the end. The beat holding the subject's last onset draws the
mine's own beat -- attack count from the subject's row, pattern from that count's patterns, the same joint weights --
CUT AT THE CLOSE: its attacks before the close slot kept, the close struck, nothing after; every later beat holds.
Cut, not filtered: Bach's mined beats never END on a beat's second semiquaver, so a filter left a subject closing on
a dotted quaver (its last note on slot 1) no pattern at all. Without the close the line's last attacks fell wherever
the beat draw put them, trailing after a subject that had already arrived.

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


def beat_patterns_of(durations: tuple[Fraction, ...], n_beats: int) -> list[tuple[int, ...]]:
    """Each beat's 16th slots struck by a line of *durations* (an empty tuple for a beat it holds through)."""
    slots: list[list[int]] = [[] for _ in range(n_beats)]
    onset: Fraction = Fraction(0)
    for duration in durations:
        cell: Fraction = onset / CELL
        assert cell.denominator == 1, f"onset {onset} is off the 16th grid the countersubject is built on"
        slots[int(cell) // BEAT_SLOTS].append(int(cell) % BEAT_SLOTS)
        onset += duration
    return [tuple(s) for s in slots]


def _close_cell(durations: tuple[Fraction, ...]) -> int:
    """The subject's last onset, in cells: where the countersubject strikes its closing note."""
    cell: Fraction = sum(durations[:-1], Fraction(0)) / CELL
    assert cell.denominator == 1, f"the subject's last onset {cell * CELL} is off the 16th grid"
    return int(cell)


def _closing_beat(*, beat: int, slot: int, row: dict[int, int], table: CsFigureTable,
                  rng: random.Random) -> CsBeat:
    """The beat holding the subject's last onset: a mined beat (the subject row's attack count, then that count's
    pattern, at their joint weight) cut at the close -- its attacks before *slot* kept, *slot* struck, none after. A
    held beat (no attacks) cut there is the close alone. On the first beat only a cut striking the downbeat counts."""
    cuts: dict[tuple[int, ...], Fraction] = {}
    for k, weight in row.items():
        patterns: dict[tuple[int, ...], int] = table.beat_patterns[k] if k > 0 else {(): 1}
        total: int = sum(patterns.values())
        for pattern, n in patterns.items():
            cut: tuple[int, ...] = tuple(s for s in pattern if s < slot) + (slot,)
            if weight > 0 and n > 0 and (beat > 0 or cut[0] == 0):
                cuts[cut] = cuts.get(cut, Fraction(0)) + Fraction(weight * n, total)
    assert cuts, f"the subject's attack row {row} gives beat {beat} no mined beat to cut at the close slot {slot}"
    slots: tuple[int, ...] = draw_one(rng, cuts)
    attacks: int = min(len(slots), ATTACK_BUCKETS[-1])
    figure: str = draw_one(rng, {f: n for f, n in table.figures_by_attacks[attacks].items() if f != HOLD})
    return CsBeat(figure=figure, onsets=tuple(beat * BEAT_SLOTS + s for s in slots))


def _echo_pattern(*, beats: list[CsBeat], row: dict[int, int], table: CsFigureTable,
                  taken: set[tuple[int, ...]]) -> tuple[int, ...] | None:
    """Bring back one early multi-attack rhythm when the mine licenses its return."""
    heard = [tuple(c - i * BEAT_SLOTS for c in beat.onsets)
             for i, beat in enumerate(beats) if len(beat.onsets) > 1]
    if len(heard) != len(set(heard)):
        return None
    return next((slots for slots in heard if slots not in taken and row.get(len(slots), 0) > 0
                 and table.beat_patterns[len(slots)].get(slots, 0) > 0), None)


def _draw_beat(*, beat: int, row: dict[int, int], table: CsFigureTable, rng: random.Random,
               taken: set[tuple[int, ...]], echo: tuple[int, ...] | None) -> CsBeat:
    if echo is None:
        counts = {k: n for k, n in row.items() if beat > 0 or k > 0}
        attacks = draw_one(rng, {k: n for k, n in counts.items()
                                if k == 0 or not set(table.beat_patterns[k]) <= taken} or counts)
        if attacks == 0:
            return CsBeat(figure=HOLD, onsets=())
        patterns = {p: n for p, n in table.beat_patterns[attacks].items() if beat > 0 or p[0] == 0}
        echo = draw_one(rng, {p: n for p, n in patterns.items() if p not in taken} or patterns)
    figure = draw_one(rng, {f: n for f, n in table.figures_by_attacks[len(echo)].items() if f != HOLD})
    return CsBeat(figure=figure, onsets=tuple(beat * BEAT_SLOTS + s for s in echo))


def draw_rhythm(*, subject_durations: tuple[Fraction, ...], metre: tuple[int, int], n_bars: int,
                table: CsFigureTable, rng: random.Random,
                avoid: tuple[tuple[Fraction, ...], ...] = (), echo_cells: bool = False) -> list[CsBeat]:
    """One countersubject rhythm over *n_bars* against the subject's *subject_durations*, closing with it. A beat
    never strikes the 16th pattern any line of *avoid* strikes in that beat where the mine offers another pattern
    (the invertible countersubject, `rhythm_answer`: Bach's first bar has no lockstep beat); none by default."""
    assert metre[1] == _BEAT_DENOMINATOR, (
        f"the countersubject figure mine records the CROTCHET beat on the 16th grid; a {metre} frame's beat is not "
        f"a crotchet, so it has no patterns -- compose that metre in x/4, or mine its own beat first")
    n_beats: int = metre[0] * n_bars  # lawcheck: L028 beats per bar (count) times bars (count) -- one unit, a coordinate conversion
    close_beat, close_slot = divmod(_close_cell(subject_durations), BEAT_SLOTS)
    taken: list[set[tuple[int, ...]]] = [set(p) for p in zip(*(beat_patterns_of(line, n_beats) for line in avoid))] \
        if avoid else [set() for _ in range(n_beats)]
    beats: list[CsBeat] = []
    for beat, subject_bucket in enumerate(subject_attack_buckets(subject_durations, n_beats)):
        row: dict[int, int] = table.beat_attacks[subject_bucket]
        if beat > close_beat:
            beats.append(CsBeat(figure=HOLD, onsets=()))
            continue
        if beat == close_beat:
            beats.append(_closing_beat(beat=beat, slot=close_slot, row=row, table=table, rng=rng))
            continue
        echo = _echo_pattern(beats=beats, row=row, table=table, taken=taken[beat]) if echo_cells else None
        beats.append(_draw_beat(beat=beat, row=row, table=table, rng=rng, taken=taken[beat], echo=echo))
    return beats
