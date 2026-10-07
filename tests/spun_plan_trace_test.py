"""realizer.spun_plan_trace: the S7.5 trace lines of a span's line plan (docs/Tier3_Design/figure_memory.md S7.5).

Pinned here, each line exactly as the formatter states it:
- a runner window's plan: the opening member over the root and the bar's octave shift, then the anchor each statement
  starting in the window opens on (a develop window: its first alone), separated by the middle dot; a TAIL window (no
  statement starts in it) states `tail` and its shift alone;
- a principal window states nothing but its breath carry and its co-run choice (L's departure lines went with L);
- the order: window by window in (bar, window) order, the runner's window before the principal's whatever the parts'
  indices (a bass-led span runs its figure on the higher index);
- a phrase breath's marks (stage BR): `breath:<mode> rhythm:<slowed|own> open:<member> carrier:<part>` on the runner
  window holding its approach, `breath:land <tier> on:<member>` on the one holding its landing, both on one window
  where it holds both -- must reject a stale statement printed in a window starting after the breath's approach P;
  `line b{bar} w{w} v{part} breath:carry` on a principal window whose onsets over P are exactly the approach rhythm
  tiled from P -- must reject the mark on a principal keeping its own rhythm there.
"""
from fractions import Fraction

import pytest

from common.constants_breath import (
    BREATH_CARRIER_PRINCIPAL,
    BREATH_CARRIER_RUNNER,
    BREATH_MODE_APPROACH,
    BREATH_MODE_HOLD,
)
from common.constants_texture import SEAT_CLASS_PRINCIPAL, SEAT_CLASS_RUNNER, SEAT_ROLE_COMPANION, SEAT_ROLE_RUNNER
from common.domain_breath import BreathTouch
from common.domain_line_plan import LinePlan, PlannedWindow, RunnerPlan
from realizer.spun_plan_trace import plan_lines
from tests import breath_runner_fixture as fx

_DOT: str = " " + chr(0x00B7) + " "


def _runner(bar: int, plan: RunnerPlan) -> PlannedWindow:
    return PlannedWindow(klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=Fraction(bar - 1),
                         win_end=Fraction(bar), notes=((Fraction(bar - 1), Fraction(1), 72, 1),), runner=plan, line=None)


def _principal(bar: int, line: LinePlan) -> PlannedWindow:
    start = Fraction(bar - 1)
    notes = ((start, Fraction(1, 2), 48, 1), (start + Fraction(1, 2), Fraction(1, 2), 52, 3))
    return PlannedWindow(klass=SEAT_CLASS_PRINCIPAL, role=SEAT_ROLE_COMPANION, win_start=start,
                         win_end=Fraction(bar), notes=notes, runner=None, line=line)


_ROTATED = RunnerPlan(seat_midi=72, shift=0, opening=2, statements=(9, 11))
_TAIL = RunnerPlan(seat_midi=72, shift=-1, opening=None, statements=())
_TAIL0 = RunnerPlan(seat_midi=48, shift=0, opening=None, statements=())
_ENTERED = RunnerPlan(seat_midi=72, shift=1, opening=4, statements=(18,))
_PLANNED = LinePlan(family="spun_dialogue", solver="planned")
_GREEDY = LinePlan(family="spun_suspension", solver="greedy")


def check_each_window_states_its_plan_in_window_order() -> None:
    """A bass-led span (runner v1, principal v0): each window's runner line; its principal states none."""
    windows = {1: {(1, 0): _runner(1, _ROTATED), (2, 0): _runner(2, _TAIL)},
               0: {(1, 0): _principal(1, _PLANNED), (2, 0): _principal(2, _PLANNED)}}
    assert plan_lines(windows=windows) == (f"plan b1 w0 third+0 s1 9{_DOT}s2 11", "plan b2 w0 tail-1")


def check_a_voice_led_entry_states_its_member_and_shift_and_a_greedy_window_states_nothing() -> None:
    """A voice-led bar entered on its fifth an octave up, one statement starting (a develop window's first anchor
    alone reads the same); its greedy principal adds no line."""
    windows = {0: {(3, 0): _runner(3, _ENTERED)}, 1: {(3, 0): _principal(3, _GREEDY)}}
    assert plan_lines(windows=windows) == ("plan b3 w0 fifth+1 s1 18",)


def _touch(kind: str, mode: str, *, span: Fraction = Fraction(1, 2)) -> BreathTouch:
    """Bar 2's breath of tests/breath_runner_fixture.py, the runner in *mode*."""
    return BreathTouch(breath=fx.breath(kind=kind, span_wholes=span), runner_mode=mode,
                       carrier=BREATH_CARRIER_RUNNER if mode == BREATH_MODE_APPROACH else BREATH_CARRIER_PRINCIPAL,
                       runner_member=0 if kind == fx.COMMA or mode == BREATH_MODE_HOLD else 2,
                       approach_rhythm=(Fraction(1, 8),), continuation_rhythm=None, slowed=True,
                       opening=0 if mode == BREATH_MODE_HOLD else 2)


def _breathing(start: Fraction, end: Fraction, notes: tuple, plan: RunnerPlan, touch: BreathTouch) -> PlannedWindow:
    return PlannedWindow(klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=start, win_end=end, notes=notes,
                         runner=plan, line=None, breath=touch)


def check_a_breath_marks_the_window_holding_its_approach_and_the_one_holding_its_landing() -> None:
    """The comma over a lower runner: it holds the dominant through bar 2's first window and lands in its second, both
    windows starting at or after P and so recording no statement; the plain landing at beat 4 of a whole-bar window
    marks both on its one window, which records the two statements starting before P."""
    comma = _touch(fx.COMMA, BREATH_MODE_HOLD)
    windows = {1: {(2, 0): _breathing(Fraction(1), Fraction(3, 2), ((Fraction(1), Fraction(1, 2), 43, 5),), _TAIL0,
                                      comma),
                   (2, 1): _breathing(Fraction(3, 2), Fraction(2), ((Fraction(3, 2), Fraction(3, 8), 48, 1),), _TAIL0,
                                      comma)}}
    assert plan_lines(windows=windows) == (
        "plan b2 w0 tail+0 breath:hold rhythm:slowed open:root carrier:principal",
        "plan b2 w1 tail+0 breath:land comma on:root")
    plain = _touch(fx.PLAIN, BREATH_MODE_APPROACH, span=Fraction(1, 4))
    notes = ((Fraction(1), Fraction(1, 4), 72, 1), (Fraction(5, 4), Fraction(1, 4), 74, 2),
             (Fraction(3, 2), Fraction(1, 8), 77, 4), (Fraction(13, 8), Fraction(1, 8), 77, 4),
             (Fraction(7, 4), Fraction(3, 16), 76, 3))
    plain_windows = {0: {(2, 0): _breathing(Fraction(1), Fraction(2), notes, _ROTATED, plain)}}
    assert plan_lines(windows=plain_windows) == (
        f"plan b2 w0 third+0 s1 9{_DOT}s2 11 breath:approach rhythm:slowed open:third carrier:runner "
        f"breath:land plain on:third",)


def check_a_principal_carrying_the_approach_rhythm_is_marked_and_one_keeping_its_own_is_not() -> None:
    """The comma over the lower runner's hold: the upper principal's window [P, landing) sounds quavers from P, the
    breath's approach rhythm -- `breath:carry`; must reject the mark on the same window in crotchets (its own rhythm),
    and on one whose quavers start after P."""
    comma = _touch(fx.COMMA, BREATH_MODE_HOLD)

    def window(onsets: tuple[Fraction, ...], length: Fraction) -> PlannedWindow:
        notes = tuple((o, length, 72 + i, 1) for i, o in enumerate(onsets))
        return PlannedWindow(klass=SEAT_CLASS_PRINCIPAL, role=SEAT_ROLE_COMPANION, win_start=Fraction(1),
                             win_end=Fraction(3, 2), notes=notes, runner=None, line=_GREEDY, breath=comma)
    eighth = Fraction(1, 8)
    carried = window(tuple(Fraction(1) + i * eighth for i in range(4)), eighth)
    assert plan_lines(windows={0: {(2, 0): carried}}) == ("line b2 w0 v0 breath:carry",)
    own = window((Fraction(1), Fraction(5, 4)), Fraction(1, 4))
    late = window(tuple(Fraction(9, 8) + i * eighth for i in range(3)), eighth)
    for kept in (own, late):
        assert plan_lines(windows={0: {(2, 0): kept}}) == ()


def check_a_stale_statement_printed_after_p_is_refused() -> None:
    """Must-reject: the landing window starts after P, where the breath replaced the figure; a statement recorded
    there would print a figure that no longer sounds."""
    stale = {1: {(2, 1): _breathing(Fraction(3, 2), Fraction(2), ((Fraction(3, 2), Fraction(3, 8), 48, 1),), _ROTATED,
                                    _touch(fx.COMMA, BREATH_MODE_HOLD))}}
    with pytest.raises(AssertionError, match="a statement recorded at or after the breath's approach"):
        plan_lines(windows=stale)


def check_no_window_states_no_line() -> None:
    assert plan_lines(windows={}) == ()
