"""cadence.final_seat.seats_in_order: a per-line close's FINAL SONORITY stands over its foundation, upper lines in order.

Lane d (fugue4 on harpsichord4_woven) and lane b (a mixed consort, C 1 / C 4): an inner part's final under the bass's -- a 6/4.
Lane b again (recorder_quartet Dm 2): the tenor's final F#5 over the soprano's D5 -- "the cadence loses its top line".
Over the foundation is HARD; among the seats that keep it, the fewest upper lines under the line below them, then the
least move, then the lowest.

Must-pass: a close in order is untouched; a unison is in order; a line under the foundation rises, and the lines above
follow where their windows let them; where a window forbids full order (a capped oboe line) the one crossing stands and
nothing else moves; a crossing line may DROP (the tenor under the alto); the nearest legal seat is taken.
A foundation whose own seat leaves an upper line no room over it drops to its nearest seat that does (a bass viol under
a bass recorder, trio_continuo).
Must-reject: an upper line with no legal seat at or above the foundation's final, under any seat of the foundation,
throws (L030).
"""
from fractions import Fraction

import pytest

from cadence.final_seat import seats_in_order

_Q = Fraction(1, 4)
_WIDE = (24, 96)


def _line(*midis: int) -> tuple:
    return tuple((i * _Q, _Q, m) for i, m in enumerate(midis))


def _seats(lines: tuple, ideal: tuple[int, ...] = (0, 0, 0, 0), windows: tuple = (_WIDE,) * 4) -> tuple[int, ...]:
    return seats_in_order(lines=lines, ideal=ideal, delta_pc=0, windows=windows)


def check_a_close_in_order_is_untouched() -> None:
    assert _seats((_line(76, 72), _line(67, 64), _line(55, 55), _line(48, 48))) == (0, 0, 0, 0)


def check_a_unison_is_in_order() -> None:
    assert _seats((_line(72, 67), _line(60, 60), _line(52, 48), _line(50, 48))) == (0, 0, 0, 0)


def check_a_line_under_the_foundation_rises_and_the_lines_above_follow() -> None:
    # the viola's G 55 under the cello's C 60 rises to G 67; the oboe's E 64 follows to E 76 under the soprano's C 84
    assert _seats((_line(86, 84), _line(65, 64), _line(57, 55), _line(62, 60))) == (0, 12, 12, 0)


def check_where_a_window_forbids_full_order_the_one_crossing_stands() -> None:
    # a narrow window: the oboe line cannot rise past 70, so the viola clears the cello and the oboe stays under it
    windows = (_WIDE, (55, 70), _WIDE, _WIDE)
    assert _seats((_line(86, 84), _line(65, 64), _line(57, 55), _line(62, 60)), windows=windows) == (0, 0, 12, 0)


def check_a_crossing_line_drops_under_the_line_above() -> None:
    # recorder_quartet Dm 2: the tenor's F#5 (78) over the soprano's D5 and the alto's A4 drops to F#4 (66)
    assert _seats((_line(76, 74), _line(72, 69), _line(81, 78), _line(53, 50))) == (0, 0, -12, 0)


def check_the_nearest_legal_seat_is_taken() -> None:
    # ideal -12 sounds under the bass; 0 is legal and nearest, though +12 also is
    assert _seats((_line(76, 72), _line(67, 64), _line(57, 55), _line(50, 48)), ideal=(0, 0, -12, 0)) == (0, 0, 0, 0)


def check_a_foundation_with_no_room_over_it_drops_an_octave() -> None:
    # trio_continuo: the bass viol's compass-centred C4 (60) leaves the bass recorder's window (52, 64) no seat for its
    # final E over it; the foundation takes its nearest seat that does, C3 (48), and the upper lines are seated over it
    windows = (_WIDE, _WIDE, (52, 64), _WIDE)
    assert _seats((_line(76, 72), _line(67, 67), _line(57, 52), _line(62, 60)), windows=windows) == (0, 0, 0, -12)


def check_a_line_with_no_seat_over_the_foundation_is_refused() -> None:
    # the tenor cannot rise above the bass's C 48 inside its window, and the bass cannot drop inside its own
    windows = (_WIDE, _WIDE, (36, 47), (44, 60))
    with pytest.raises(AssertionError, match="cannot sound its last note at or above the foundation"):
        _seats((_line(76, 72), _line(67, 64), _line(45, 43), _line(50, 48)), windows=windows)
