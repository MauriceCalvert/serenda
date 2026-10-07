"""mine_spun_cost_reads -- the note predicates `mine_spun_cost_lines` counts with: the solve's own rules
(`planner.spun_line_tiers`,
`spun_line_rock`, `realizer.spun_vertical.clears_the_figure`) restated on two corpus lines.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_figuration import FIGURATION_SUPPORT_CLEARANCE
from common.constants_piece import PIECE_RUB_SEMITONE_CLASSES
from common.domain import Note

OCTAVE: int = 12
_STEP_MAX: int = 2               # a step, in semitones (PIECE_STEP_MAX_SEMITONES)
_SECOND_SEVENTH: frozenset[int] = frozenset({1, 2, 10, 11})


def sign(x: int) -> int:
    return (x > 0) - (x < 0)


def at(line: list[Note], t: Fraction) -> Note | None:
    return next((n for n in line if n.onset <= t < n.onset + n.duration), None)


def stepped(line: list[Note], i: int) -> bool:
    """Whether note *i* is approached AND left by a step."""
    if i == 0 or i + 1 >= len(line):
        return False
    return (0 < abs(line[i].pitch - line[i - 1].pitch) <= _STEP_MAX
            and 0 < abs(line[i + 1].pitch - line[i].pitch) <= _STEP_MAX)


def returns(line: list[Note], i: int) -> bool:
    """Note *i* RETURNS: its pitch class is the one two back and not the one just before (`spun_line_rock`)."""
    return i >= 2 and line[i].pitch % OCTAVE == line[i - 2].pitch % OCTAVE != line[i - 1].pitch % OCTAVE


def rocks(line: list[Note], i: int) -> bool:
    """`spun_line_rock.rock_step`'s rule with no drawn model: a return after a return (a see-saw x-y-x-y) or after a
    return two back (a pivot x-y-x-z-x)."""
    return returns(line, i) and (returns(line, i - 1) or returns(line, i - 2))


def bar_of(t: Fraction, bar: Fraction) -> int:
    return int(t // bar)


def parallel_dissonance(*, prev: Note, cur: Note, other: list[Note]) -> bool:
    """`pdiss`: *prev* -> *cur* against the other voice's notes sounding at their two onsets, the same second /
    seventh class both times, both voices moving."""
    before = at(other, prev.onset)
    now = at(other, cur.onset)
    if before is None or now is None or prev.pitch == cur.pitch or before.pitch == now.pitch:
        return False
    first, second = (before.pitch - prev.pitch) % OCTAVE, (now.pitch - cur.pitch) % OCTAVE
    return first == second and first in _SECOND_SEVENTH


def rubs(note: Note, other: list[Note]) -> bool:
    """`semitone_rub_pcs`' read: some note of *other* sounding during *note* a semitone class off it."""
    end = note.onset + note.duration
    return any(n.onset < end and n.onset + n.duration > note.onset
               and (n.pitch - note.pitch) % OCTAVE in PIECE_RUB_SEMITONE_CLASSES for n in other)


def short(note: Note, other: list[Note], bar: Fraction) -> bool | None:
    """`clears_the_figure`'s read against the other voice's BAR extreme on the side it sounds (None: no other note in
    the bar): the gap under its lowest note, or over its highest, under the ruled clearance."""
    here = [n.pitch for n in other if bar_of(n.onset, bar) == bar_of(note.onset, bar)]
    if not here:
        return None
    above = sum(here) / len(here) > note.pitch
    gap = min(here) - note.pitch if above else note.pitch - max(here)
    return gap < FIGURATION_SUPPORT_CLEARANCE
