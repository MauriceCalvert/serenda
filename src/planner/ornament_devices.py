"""The ARIOSO's ORNAMENTS (docs/Tier3_Design/toccata/toccata_implement.md S4f item 3; the operator, 2026-10-08: *"bach
uses 1/32 to add rhythmic variety, we have none"*): a written 32nd figure on the sigh's note, as Bach writes his trill
on the appoggiatura before it resolves (913/1 b15-19 every half bar, 910/1 b23 and b26; his 64ths are 32nds here, the
operator's limit of 2026-10-07, toccata.md S6k.5).

An ornament takes a cell's TOP line, or its BASS where the sigh sounds there (Bach trills and runs in the bass and the
tenor too: 915/1 b20, 913/1 b22-27, 910/1 b21 and b24), and, on its longest note of an eighth or more that moves on by a STEP (one or two
semitones to the next attack; the latest such note on a tie), holds the note for its length less an eighth and fills
that last eighth with four 32nds -- by where the note goes next (the critique's minor 2: a turn before a fall would
sound the resolution as a 32nd first):
- a TRILL where it FALLS on: the upper neighbour first, the note, the upper neighbour, the note;
- a TURN where it RISES on: the upper neighbour, the note, the lower neighbour, the note.
Where the hold is nothing the 32nds begin the note, the upper neighbour on its beat (Bach's trill from above). The
neighbours are one scale step away (`chordal_figure.generic` maps the line's two-semitone steps to one), entered and
left by step, so no ornament note is a wrong note (`chordal_figure.unresolved`).

An ornament APPLIES only where the top has such a note, the hold is a legal value (`VALID_DURATIONS`: never a dotted
16th, a 5/32 or a 64th), and an unheld trill would not open on the note before it struck again (a note reached by a
step DOWN has that note as its upper neighbour: S6l.6's stammer). Elsewhere `ornamented` returns None and the half bar
keeps its sigh plain; it never snaps. `clean` refuses, over a slot, an ornament whose 32nds sound an augmented second
(a raised natural beside its neighbour: F-G#-F over V in minor), which the checker does not read.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants_duration import VALID_DURATIONS
from common.domain import HarmonicSlot
from planner.cell_rows import CellRow, Line
from planner.chordal_figure import generic, line_notes

TRILL: str = "trill"
TURN: str = "turn"

_FIGURE: Fraction = Fraction(1, 8)          # the ornament fills the note's last eighth
_THIRTY_SECOND: Fraction = Fraction(1, 32)
_STEP: int = 2                              # a neighbour lies a scale step away: two semitones, mapped diatonically
_MOVES_ON: tuple[int, int] = (1, 2)         # the note moves on by a step: this many semitones, either way
_AUGMENTED_SECOND: int = 3                  # semitones; no ornament's 32nds move by it
_CLEAN_OCTAVE: int = 60                     # the octave `clean` tries its heads in: the reading is octave-free
# Each ornament's four 32nds as steps from the note: up, back; then up or down, back.
_STEPS: dict[str, tuple[int, int, int, int]] = {TRILL: (_STEP, -_STEP, _STEP, -_STEP),
                                                TURN: (_STEP, -_STEP, -_STEP, _STEP)}
# A size in scale steps as the semitones `generic` maps back to it (unison to seventh; an octave is seven steps).
_SEMITONES_OF: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
_OCTAVE_STEPS: int = 7
_OCTAVE: int = 12


def _semitones(steps: int) -> int:
    """A move of *steps* scale steps written as semitones that `chordal_figure.generic` reads back as *steps*."""
    size: int = abs(steps)
    out: int = _OCTAVE * (size // _OCTAVE_STEPS) + _SEMITONES_OF[size % _OCTAVE_STEPS]  # lawcheck: L028 octaves
    return out if steps >= 0 else -out


def _carries(line: Line, i: int) -> bool:
    """Whether note *i* of *line* can carry an ornament (module docstring): an eighth or more, moving on by a step, its
    hold legal, and, unheld, not reached by a step down."""
    hold: Fraction = line.lengths[i] - _FIGURE
    return (hold >= 0 and _MOVES_ON[0] <= abs(line.steps[i + 1]) <= _MOVES_ON[1]
            and (hold in VALID_DURATIONS if hold else generic(line.steps[i]) + generic(_STEP) != 0))


def _target(line: Line) -> int | None:
    """The index of the note the ornament takes (module docstring): the longest that can, the latest on a tie."""
    fit = [i for i in range(len(line.onsets) - 1) if _carries(line, i)]
    return max(fit, key=lambda i: (line.lengths[i], i)) if fit else None


def ornamented(cell: CellRow, *, part: str = "top") -> tuple[CellRow, str] | None:
    """*cell* with its ornament on its *part* line ("top" or "bass": the sigh's carrier), and the ornament's name; None
    where none applies (module docstring)."""
    assert part in ("top", "bass"), f"an ornament takes the top or the bass line, not {part!r}"
    line: Line = getattr(cell, part)
    i = _target(line)
    if i is None:
        return None
    hold: Fraction = line.lengths[i] - _FIGURE
    name: str = TRILL if line.steps[i + 1] < 0 else TURN
    up, back, turn, home = _STEPS[name]
    # With no hold the step into the note leads to its upper neighbour instead: one scale step further, counted in
    # scale steps (two semitone steps do not add diatonically).
    into: int = generic(line.steps[i]) + generic(up)
    o: Fraction = line.onsets[i]
    head: list[tuple[Fraction, int]] = [(o, line.steps[i])] if hold else []
    start: Fraction = o + hold
    figure = [(start, up if hold else _semitones(into)), (start + _THIRTY_SECOND, back),
              (start + 2 * _THIRTY_SECOND, turn), (start + 3 * _THIRTY_SECOND, home)]
    onsets = line.onsets[:i] + tuple(t for t, _s in head + figure) + line.onsets[i + 1:]
    steps = line.steps[:i] + tuple(s for _t, s in head + figure) + line.steps[i + 1:]
    return replace(cell, **{part: Line(onsets, steps)}), name


def clean(*, line: Line, onset: Fraction, slot: HarmonicSlot, quick: Fraction = _THIRTY_SECOND,
          by_step: bool = False) -> bool:
    """Whether *line*, played over *slot* from any of its chord tones, moves into or out of a 32nd by no augmented
    second (module docstring): every head is read, since the search chooses the head later.

    The ARIOSO (toccata.md S6t.2, S6t.4) widens it twice:
    - *quick*: every note that short or shorter is read, since the sigh divided in 16ths steps to its neighbours too
      (the critique's M5: E-flat-F-sharp over V in minor);
    - *by_step*: an augmented second is a move of ONE scale step over three semitones, and a minor third (two steps) is
      none. The 16ths' turns move by thirds, and read as three semitones alone, every divided sigh was refused.

    The FAST section keeps the reading it was approved under, three semitones beside a 32nd (S6t.6: by_step there chose
    another subject on Gm/1005, whose fast section his ear had approved)."""
    for pc in sorted(slot.chord_pcs):
        head: int = _CLEAN_OCTAVE + pc
        notes = line_notes(line=line, onset=onset, head=head, slot=slot)[0]
        pitches = [head] + [m for _o, _d, m in notes]
        lengths = [None] + [d for _o, d, _m in notes]
        # The scale steps between the pitches: the line's own, after the head sounded alone where it does.
        moves = [0] * (len(pitches) - 1 - len(line.steps)) + [generic(s) for s in line.steps]
        if any(abs(b - a) == _AUGMENTED_SECOND and (abs(moves[k]) == 1 or not by_step)
               and any(d is not None and d <= quick for d in lengths[k:k + 2])
               for k, (a, b) in enumerate(zip(pitches, pitches[1:]))):
            return False
    return True
