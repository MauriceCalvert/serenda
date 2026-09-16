# Duration convention: whole-note units; the construction works in 16th CELLS.

"""The line countersubject's RHYTHM, drawn beat by beat in conversation with the frozen subject
(sg_engaging_subjects_solution.md 4.7 item 2).

Bach's countersubject answers its subject's rhythm, it does not copy it: per beat, how many attacks it makes is
drawn from the mine's row for the subject's own attacks in that beat, which 16th slots they strike from the mine's
patterns for that many attacks, and which figure they make from the figures beats of that many attacks made. A
beat of no attack HOLDS the previous note; the first beat always strikes its downbeat, because the countersubject
enters with its subject (a rest is not constructed). Only the 4/4 crotchet beat is mined; any other metre refuses.
"""
import random
from dataclasses import dataclass
from fractions import Fraction

from counterpoint.cs_build_draw import draw_one
from counterpoint.cs_build_table import ATTACK_BUCKETS, BEAT_SLOTS, CsFigureTable

CELL: Fraction = Fraction(1, 16)
HOLD: str = "hold"
_METRE: tuple[int, int] = (4, 4)
_BEATS_PER_BAR: int = 4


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
    assert tuple(metre) == _METRE, (
        f"the countersubject figure mine records the 4/4 crotchet beat on the 16th grid; a {metre} frame has no "
        f"beat patterns -- sweep a 4/4 line frame, or mine that metre's patterns first")
    n_beats: int = _BEATS_PER_BAR * n_bars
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
