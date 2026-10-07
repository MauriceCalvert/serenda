"""The preference count read over the line's SUFFIX (`weave_walk_prefs.base_of` / `half_breaches`,
design_fortspinnung.md S8.13.20 C1): every breach a new note can make reads notes inside the suffix -- from the bar
line two bars before the first new note, at least eight notes, and always the foundation's note before the walk -- so
the count equals the whole-line count (`added`). Each fixture builds a line whose breaches straddle a cut: a cut too
short MUST give a different count (the reach is real), the chosen suffix MUST agree.

The fixture episode (`tests.weave_walk_fixture`): bars 3-4 of A minor 4/4, its half bars at 2, 5/2, 3, 7/2; the
foundation's material ends at bar 3 unless a fixture holds it longer. Positions: A2 14, B2 15, C3 16, ... (A minor).
"""
from fractions import Fraction

from tests.weave_walk_fixture import note, walk_context, walk_frame
from weave.weave_walk_prefs import added, base_of, breaches, half_breaches
from weave.weave_walk_seat import BassNote

F = Fraction
Q = F(1, 8)
# A minor's diatonic positions (A2 = 14) for the pitches the fixtures use
_POS: dict[int, int] = {43: 13, 45: 14, 47: 15, 48: 16, 50: 17, 52: 18, 53: 19, 55: 20, 57: 21, 59: 22, 60: 23, 62: 24,
                        64: 25, 65: 26, 67: 27, 69: 28, 71: 29, 72: 30, 74: 31}


def _line(pitches: list[int], at: Fraction) -> list[BassNote]:
    return [BassNote(_POS[p], p, at + i * Q, Q) for i, p in enumerate(pitches)]


def _suffix_count(fr, line: list[BassNote], notes: list[BassNote], tail: list[BassNote], k: int,
                  pending: bool) -> int:
    """``half_breaches`` with no uppers (SPACING holds) and the arrival made: the suffix's ``added``. A *pending*
    line ends on the seat this half bar starts from."""
    bass = line[:-1] if pending else line
    seat = line[-1] if pending else notes[0]
    base = base_of(fr, k, bass, [], seat, pending, [])
    return half_breaches(fr, base, ([line[-1]] if pending else []) + notes, tail, False, True)


# --- a circle, a turn and a bar-seat pair straddling a too-short cut -------------------------------------------------

# 16 quavers before the walk (bars 1-2, read as walk notes for the count), bar 3 of the walk, then bar 4's first half
# bar: its seat D3 a step from bar 3's seat (GS2), the turn E3 D3 E3 at bar 3's last quaver (N1), the circle F3 E3 D3
# E3 F3 closing on the second new note (the circle).
_BEFORE: list[int] = [60, 62, 64, 65, 67, 69, 71, 72, 74, 72, 71, 69, 67, 65, 64, 62]
_BAR3: list[int] = [50, 52, 53, 55, 57, 53, 52, 50]
_NEW: list[int] = [52, 53, 55, 57]


def _straddled():
    line = _line(_BEFORE, F(0)) + _line(_BAR3, F(2))
    return walk_frame(), line, _line(_NEW, F(3)), _line([59], F(7, 2))


def check_a_too_short_cut_changes_the_count() -> None:
    fr, line, notes, tail = _straddled()
    full: int = added(fr, line, notes + tail, None)
    short = line[-1:]
    assert breaches(fr, short + notes + tail) - breaches(fr, short) != full, "the reach is real"


def check_the_chosen_suffix_agrees_with_the_whole_line() -> None:
    fr, line, notes, tail = _straddled()
    assert _suffix_count(fr, line, notes, tail, 2, False) == added(fr, line, notes + tail, None)


def check_the_chosen_suffix_actually_cuts_the_line() -> None:
    fr, line, notes, _tail = _straddled()
    base = base_of(fr, 2, line, [], notes[0], False, [])
    assert len(base.line) < len(line), "the suffix is shorter than the line"
    assert base.line[0] is line[0], "the foundation's note before the walk is always kept"


# --- prev_bass held from three bars back --------------------------------------------------------------------------------

def _held_frame(pitch: int):
    """The foundation's note before the walk BEGAN in bar 1 and is held to bar 4's downbeat (*pitch*)."""
    notes = [n for n in walk_context() if n.voice != 2 or n.onset >= F(2)] + [note(2, pitch, F(1, 2), F(5, 2))]
    return walk_frame(notes=notes)


def check_gs1_at_the_first_half_bar_counts_a_prev_bass_equal_to_the_seat() -> None:
    fr = _held_frame(50)
    prev = BassNote(_POS[50], 50, F(1, 2), F(5, 2))
    notes = _line([50, 52, 53, 55], F(3))           # the first walking half bar seats D3, prev_bass's pitch
    tail = _line([57], F(7, 2))
    full: int = added(fr, [prev], notes + tail, None)
    assert full > 0, "GS1: the seat repeats prev_bass's pitch across the half bars"
    assert _suffix_count(fr, [prev], notes, tail, 2, False) == full


# --- the nine-note shape -----------------------------------------------------------------------------------------------

def _nine():
    """prev_bass E3 held from bar 1, a three-quaver lead-in F3 G3 F3, the walked half bar from 5/2 seated
    E3 -- a CIRCLE closing on the seat against prev_bass four notes back -- and the pending seat at bar 4; the new half
    bar closes a second circle in the next half bar, so the seat's circle counts (consecutive half bars)."""
    notes = [n for n in walk_context() if n.voice != 2 or n.onset >= F(2)] + [note(2, 52, F(1, 2), F(13, 8))]
    fr = walk_frame(notes=notes)
    prev = BassNote(_POS[52], 52, F(1, 2), F(13, 8))
    lead = _line([53, 55, 53], F(17, 8))
    walked = _line([52, 50, 48, 47], F(5, 2))
    pending = _line([45], F(3))
    return fr, [prev] + lead + walked + pending, _line([48, 50, 52], F(25, 8)), _line([43], F(7, 2))


def check_a_suffix_of_eight_loses_the_seats_circle() -> None:
    fr, line, new, tail = _nine()
    assert len(line) == 9
    full: int = added(fr, line, new + tail, None)
    eight = line[1:]
    assert breaches(fr, eight + new + tail) - breaches(fr, eight) != full


def check_the_chosen_suffix_keeps_the_seats_circle() -> None:
    fr, line, new, tail = _nine()
    assert _suffix_count(fr, line, new, tail, 2, True) == added(fr, line, new + tail, None)
