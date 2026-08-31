"""The delayed voice breathes at the bar (weave_line.breathe_tail).

A voice entering ``delta`` late drops the tail that would overhang so it ends BY the bar line --
the discipline that keeps the assembler's following fill grid-aligned (no leading general pause).
The must-reject fixture: a follower that drops NOTHING overhangs the bar, which is the defect this
function exists to prevent.
"""
from __future__ import annotations

from fractions import Fraction as F

from weave.weave_line import WeaveLine, breathe_tail


def _bar_of_four() -> WeaveLine:
    """A one-bar line of four crotchets (total == 1)."""
    return WeaveLine((1, 2, 3, 4), (F(1, 4),) * 4, (0, 1, 2, 3), "L")


class CheckBreatheTail:
    def check_no_delay_drops_nothing(self) -> None:
        assert breathe_tail(_bar_of_four(), F(0)) == 0

    def check_quarter_delay_drops_the_overhang(self) -> None:
        # entered 1/4 late, a full-bar line must shed its last 1/4 to end by the bar
        assert breathe_tail(_bar_of_four(), F(1, 4)) == 1

    def check_half_delay_drops_two(self) -> None:
        assert breathe_tail(_bar_of_four(), F(1, 2)) == 2

    def check_kept_prefix_ends_by_the_bar(self) -> None:
        line = _bar_of_four()
        for delta in (F(1, 4), F(1, 2), F(3, 4)):
            drop = breathe_tail(line, delta)
            kept = sum(line.durations[: len(line.durations) - drop], F(0))
            assert delta + kept <= line.total, (delta, drop, kept)

    def check_never_drops_the_head(self) -> None:
        # even a delay wider than every kept note leaves the head sounding (the overlap)
        head_heavy = WeaveLine((1, 2, 3), (F(3, 4), F(1, 8), F(1, 8)), (0, 1, 2), "H")
        assert breathe_tail(head_heavy, F(3, 4)) == len(head_heavy.degrees) - 1

    def check_undelayed_full_line_is_untouched(self) -> None:
        # the un-breathed follower (delta 0) is the defect: it keeps every note and overhangs
        # when actually entered late -- breathe_tail(delta) with delta > 0 is what trims it.
        line = _bar_of_four()
        assert breathe_tail(line, F(0)) == 0
        assert breathe_tail(line, F(1, 4)) > 0
