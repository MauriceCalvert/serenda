"""realizer.spun_parallel_probe + planner.spun_corun_successor: the shadow's breath landing re-strike, asked without
refusing (stage A3b's cure of C_17 b16, design rev 3.5).

A shadow window of bar 2 (C major, the runner above on A4 then C5, the shadow seated at C3) carrying a plain breath
that lands at 3/2: the shadow first strikes the sixth below A4, in the octave its seam shift joins to its part's last
note. Seeded near C3 it strikes C3 and its landing at its own seat (C3) would re-strike -- the probe says True, and
`seat_member` (the shadow's own step) refuses exactly there; seeded an octave higher it strikes C4, lands C3, and the
probe says False. MUST REJECT: a re-striking close read as clean (the C_17 case); a successor of another family read
at all.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_figuration_spec
from planner.spun_corun_successor import strikes_again
from realizer.spun_parallel import spin_bar_parallel
from realizer.spun_parallel_probe import landing_strikes_again
from tests.breath_window_fixture import C3, PLAIN, a_breath_window, a_note, a_touch

_F = Fraction
_RUNNER = ((_F(1), _F(1, 2), 69, 6), (_F(3, 2), _F(1, 2), 72, 1))


def _window(seed_pitch: int):
    return a_breath_window(touch=a_touch(kind=PLAIN), runner_above=True, base_pos=C3, runner_notes=_RUNNER,
                           prev_second=(a_note(onset=_F(7, 8), pitch=seed_pitch),))


def check_a_close_that_makes_the_landing_restrike_is_read_as_such() -> None:
    low, high = _window(47), _window(59)
    assert landing_strikes_again(low), "seeded at B2 the shadow strikes C3 and would land on C3 again"
    with pytest.raises(AssertionError, match="a landing never re-strikes"):
        spin_bar_parallel(low, None)
    assert not landing_strikes_again(high), "seeded at B3 the shadow strikes C4 and lands on C3"
    notes, _last = spin_bar_parallel(high, None)
    assert notes[-1][2] == 48 and notes[0][2] != 48, notes


def check_no_breath_is_no_restrike() -> None:
    plain = a_breath_window(touch=None, runner_above=True, base_pos=C3, runner_notes=_RUNNER,
                            prev_second=(a_note(onset=_F(7, 8), pitch=47),))
    assert not landing_strikes_again(plain)


def check_a_successor_of_another_family_is_not_read() -> None:
    """`strikes_again` reads only a following SHADOW of the co-run's own part: none, or another family, is False
    before any window is built."""
    note = (_F(7, 8), _F(1, 8), 47, 7)
    assert not strikes_again(after=None, part=1, last=note, plan=None, scoring=None, metre=(4, 4), sounded={})
    held = replace(a_figuration_spec(), figure_family="spun_gesture")
    assert not strikes_again(after=held, part=1, last=note, plan=None, scoring=None, metre=(4, 4), sounded={})

