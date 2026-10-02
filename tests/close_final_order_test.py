"""cadence.final_seat.seats_over_foundation: a per-line close's FINAL SONORITY stands over its foundation.

Lane d (fugue4 on harpsichord4_woven; lane b's quadro C 1 and C 4): two narrowly overlapping compasses seated each
line on its own, and an inner part's final G landed under the bass's C -- a 6/4 over the wrong bass. The guard
re-seats only an upper line whose last note would sound under the foundation's, to the nearest of its OWN legal seats
at or above it. Upper lines crossing each other are left (they keep the chord over its bass; lifting one past another
cascaded the oboe out of quadro's compass).

Must-pass: a close over its foundation is returned untouched; a unison with the foundation's final is lawful; a line
under the foundation moves by an octave to the nearest legal seat above it, and nothing else moves; an upper line left
under ANOTHER upper line by that move is untouched; the nearest legal seat is taken.
Must-reject: an upper line with no legal seat at or above the foundation's final throws (L030), never renders the
chord over a wrong bass.
"""
from fractions import Fraction

import pytest

from cadence.final_seat import seats_over_foundation

_Q = Fraction(1, 4)
_WIDE = (24, 96)


def _line(*midis: int) -> tuple:
    return tuple((i * _Q, _Q, m) for i, m in enumerate(midis))


def check_a_close_over_its_foundation_is_untouched() -> None:
    lines = (_line(76, 72), _line(67, 64), _line(55, 55), _line(48, 48))
    assert seats_over_foundation(lines=lines, ideal=(0, 0, 0, 0), delta_pc=0, windows=(_WIDE,) * 4) == (0, 0, 0, 0)


def check_a_unison_with_the_foundation_s_final_is_lawful() -> None:
    lines = (_line(72, 67), _line(60, 60), _line(52, 48), _line(50, 48))
    assert seats_over_foundation(lines=lines, ideal=(0, 0, 0, 0), delta_pc=0, windows=(_WIDE,) * 4) == (0, 0, 0, 0)


def check_a_line_under_the_foundation_moves_up_one_octave_and_nothing_else_moves() -> None:
    # the viola's final G (55) sounds under the cello's C (60): quadro's 6/4
    lines = (_line(86, 84), _line(65, 64), _line(57, 55), _line(62, 60))
    assert seats_over_foundation(lines=lines, ideal=(0, 0, 0, 0), delta_pc=0, windows=(_WIDE,) * 4) == (0, 0, 12, 0)


def check_upper_lines_crossing_each_other_are_left() -> None:
    # the viola rises to G 67 over the oboe's E 64: the chord still stands over the cello's C, so the oboe stays
    lines = (_line(86, 84), _line(65, 64), _line(57, 55), _line(62, 60))
    windows = (_WIDE, (55, 70), _WIDE, _WIDE)   # the oboe could not rise past 67 anyway
    assert seats_over_foundation(lines=lines, ideal=(0, 0, 0, 0), delta_pc=0, windows=windows) == (0, 0, 12, 0)


def check_the_nearest_legal_seat_is_taken() -> None:
    # ideal -12 sounds under the bass; 0 is legal and nearest, though +12 also is
    lines = (_line(76, 72), _line(67, 64), _line(57, 55), _line(50, 48))
    assert seats_over_foundation(lines=lines, ideal=(0, 0, -12, 0), delta_pc=0, windows=(_WIDE,) * 4) == (0, 0, 0, 0)


def check_a_line_with_no_seat_over_the_foundation_is_refused() -> None:
    lines = (_line(76, 72), _line(67, 64), _line(45, 43), _line(50, 48))
    windows = (_WIDE, _WIDE, (36, 47), _WIDE)   # the tenor cannot rise above the bass's C 48 inside its window
    with pytest.raises(AssertionError, match="cannot sound its last note at or above the foundation"):
        seats_over_foundation(lines=lines, ideal=(0, 0, 0, 0), delta_pc=0, windows=windows)
