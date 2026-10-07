"""planner.phrase_breath_held: what a phrase breath holds (the BR design's S4.2, S5.3).

- `continue_hold`: a hold struck at P whose part's previous note in the same window ends at P on the hold's pitch
  CONTINUES it as one RawNote from that note's onset; another pitch, a gap before P, or no note before it in the window
  leaves the notes untouched -- must reject a hold re-strike written.
"""
from fractions import Fraction

from planner.phrase_breath_held import continue_hold

_P = Fraction(1)
_Q = Fraction(1, 8)


def check_a_hold_on_its_parts_sounding_pitch_continues_that_note() -> None:
    """The bass's G2 from 7/8 to P, then the hold G2 from P: one G2 from 7/8. Must reject the re-strike: no note is
    struck at P on the pitch sounding into it."""
    notes = ((Fraction(3, 4), _Q, 45, 6), (Fraction(7, 8), _Q, 43, 5), (_P, Fraction(1, 2), 43, 5))
    got = continue_hold(notes, _P)
    assert got == ((Fraction(3, 4), _Q, 45, 6), (Fraction(7, 8), _Q + Fraction(1, 2), 43, 5))
    assert not any(o == _P for o, _d, _m, _g in got)


def check_another_pitch_a_gap_or_no_earlier_note_leaves_the_hold_struck() -> None:
    other = ((Fraction(7, 8), _Q, 45, 6), (_P, Fraction(1, 2), 43, 5))
    gap = ((Fraction(3, 4), _Q, 43, 5), (_P, Fraction(1, 2), 43, 5))
    first = ((_P, Fraction(1, 2), 43, 5), (Fraction(3, 2), Fraction(3, 8), 48, 1))
    assert continue_hold(other, _P) == other and continue_hold(gap, _P) == gap and continue_hold(first, _P) == first

