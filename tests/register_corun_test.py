"""planner.register_corun: the register stage's part of a co-run turn (design S3.3, critique 2's N4; A3b.3 revision 5).
Hand-built seats in MIDI.

MUST REJECT: a seat path with the wrong net sign chosen over a right one; two reversals chosen over one; a repeated
same-root seat unpriced; a bar with no seat answered by a path instead of a refusal; a reach narrower than its cell's
(the reach is the widest of the cells -- the head's own since A3b.3).
"""
from fractions import Fraction

import pytest

from common.domain import GestureCell
from planner.register_corun import corun_reach, corun_seat_path, directed_homes, path_price
from register.seat_window import cell_reach

_Q = Fraction(1, 4)


def check_the_reach_is_the_widest_of_the_cells() -> None:
    up, down = GestureCell(intervals=(2, 2), durations=(_Q,) * 3), GestureCell(intervals=(-3, 1), durations=(_Q,) * 3)
    reach = corun_reach(cells=[up, down])
    assert reach == (4, 3)
    assert all(reach[0] >= cell_reach(c.intervals)[0] and reach[1] >= cell_reach(c.intervals)[1] for c in (up, down))
    assert corun_reach(cells=[up]) == cell_reach(up.intervals), "one cell, the head: its own reach"


def check_the_directed_homes_step_the_events_way() -> None:
    assert directed_homes(entry=50.0, bars=3, direction=-1) == (50.0, 50.0 - 12 / 7, 50.0 - 24 / 7)


def check_the_wrong_net_sign_loses_to_the_right_one() -> None:
    path = corun_seat_path(seats=[[60], [62], [52, 64]], homes=[60.0, 60.0, 52.0], direction=1, panel=(20, 3))
    assert path == (60, 62, 64), "the net sign is priced above the distance to the home"


def check_two_reversals_lose_to_one() -> None:
    path = corun_seat_path(seats=[[60], [64, 57], [59, 62], [65]], homes=[60.0, 64.0, 59.0, 65.0], direction=1,
                           panel=(20, 4))
    moves = [b - a for a, b in zip(path, path[1:])]
    assert sum(1 for a, b in zip(moves, moves[1:]) if (a > 0) != (b > 0)) <= 1, path


def check_a_repeated_seat_is_priced() -> None:
    assert path_price(path=(60, 60, 64), homes=(60.0, 60.0, 64.0), direction=1)[2] == 1
    assert corun_seat_path(seats=[[60], [60, 62], [64]], homes=[60.0, 60.0, 64.0], direction=1,
                           panel=(20, 3)) == (60, 62, 64)


def check_a_bar_with_no_seat_is_refused() -> None:
    with pytest.raises(AssertionError, match="each non-empty"):
        corun_seat_path(seats=[[60], []], homes=[60.0, 62.0], direction=1, panel=(20, 2))
