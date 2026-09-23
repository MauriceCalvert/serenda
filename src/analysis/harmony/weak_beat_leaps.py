"""WEAK-beat dissonance struck against a held note: is it passing, or leapt into AND out of?

W7. The stretto certifier costs every weak-beat dissonance as 'passing' and fails only the tritone
(`subject_dcp_stretto._check_verdict`); it never asks how the dissonant note moves. Blind Bob
refused a certified mirror stretto (`prize_Am_15_193` @3/8) for a ninth struck at beat 3.5, leapt
into and left by leap by the upper voice over a held bass: 'two chords at once'. This census asks
Bach the question the certifier never does.

The unit is an ATTACK of one voice on a weak position (not `theory.metre.is_strong_beat_onset`)
while the other voice HOLDS a note begun earlier, the two forming a dissonant class (2nds, 4th,
tritone, 7ths -- `strong_beat_dissonance.DISSONANT_CLASSES`). The struck note is classed by its own
motion to and from CONTIGUOUS neighbours: `step` (in or out by a step -- the passing, neighbour,
appoggiatura and escape shapes), `leapt` (a leap in AND a leap out, both contiguous: the shape Bob
refused), or `open` (no contiguous neighbour on a side, so its motion cannot be read).

The note reading is `strong_beat_dissonance`'s, so the two censuses share one reading; the stored
duration is the inter-onset interval, truncated where a gate is held, so a truncated hold reads as
ended and `held` points are a LOWER bound.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from analysis.harmony.strong_beat_dissonance import DISSONANT_CLASSES, Note, note_at
from theory.metre import is_strong_beat_onset

_SEMITONES: int = 12
_STEP_SEMITONES: int = 2
STEP, LEAPT, OPEN = "step", "leapt", "open"
SHAPES: tuple[str, ...] = (STEP, LEAPT, OPEN)


@dataclass(frozen=True)
class WeakCensus:
    """One movement's weak-beat struck-against-held dissonances, by the struck note's shape."""
    points: int
    shapes: dict[str, int]


def _shape(*, rows: list[Note], note: Note) -> str:
    """The struck note's motion to and from its contiguous neighbours in its own voice."""
    before: "Note | None" = next((n for n in rows if n[0] + n[1] == note[0]), None)
    after: "Note | None" = note_at(rows=rows, t=note[0] + note[1])
    if before is None or after is None or after[0] != note[0] + note[1]:
        return OPEN
    into: int = abs(note[2] - before[2])
    out: int = abs(after[2] - note[2])
    return LEAPT if into > _STEP_SEMITONES and out > _STEP_SEMITONES else STEP


def census(*, upper: list[Note], lower: list[Note], metre: tuple[int, int]) -> WeakCensus:
    """Every weak-position attack of one voice against a held note of the other, dissonant."""
    shapes: dict[str, int] = {name: 0 for name in SHAPES}
    for struck_rows, held_rows, is_upper in ((upper, lower, True), (lower, upper, False)):
        for note in struck_rows:
            if is_strong_beat_onset(note[0], metre):
                continue
            held: "Note | None" = note_at(rows=held_rows, t=note[0])
            if held is None or held[0] >= note[0]:
                continue
            hi, lo = (note, held) if is_upper else (held, note)
            if (hi[2] - lo[2]) % _SEMITONES not in DISSONANT_CLASSES:  # lawcheck: L028 interval class
                continue
            shapes[_shape(rows=struck_rows, note=note)] += 1
    return WeakCensus(points=sum(shapes.values()), shapes=shapes)
