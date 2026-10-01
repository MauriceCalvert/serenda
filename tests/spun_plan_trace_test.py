"""realizer.spun_plan_trace: the S7.5 trace lines of a span's line plan (docs/Tier3_Design/figure_memory.md S7.5).

Pinned here, each line exactly as the formatter states it:
- a runner window's plan: the opening member over the root and the bar's octave shift, then the anchor each statement
  starting in the window opens on (a develop window: its first alone), separated by the middle dot; a TAIL window (no
  statement starts in it) states `tail` and its shift alone;
- a principal window's departures (the checker's own address, G's and L's notes, the members cured) and its uncured
  members (with the protection that blocked the cure), in the checker's own pitch names; a greedy window states
  nothing;
- the order: window by window in (bar, window) order, the runner's window before the principal's whatever the parts'
  indices (a bass-led span runs its figure on the higher index).
"""
from fractions import Fraction

from common.constants_texture import SEAT_CLASS_PRINCIPAL, SEAT_CLASS_RUNNER, SEAT_ROLE_COMPANION, SEAT_ROLE_RUNNER
from common.domain_line_plan import Departure, LinePlan, MemberRef, PlannedWindow, Residual, RunnerPlan
from realizer.spun_plan_trace import plan_lines

_DOT: str = " " + chr(0x00B7) + " "
_METRE: tuple[int, int] = (4, 4)
_CURED = MemberRef(onset=Fraction(1, 2), voices=(0, 1), pitches=(74, 50, 76, 52))
_LEFT = MemberRef(onset=Fraction(3, 2), voices=(0, 1), pitches=(72, 55, 72, 48))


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
_ENTERED = RunnerPlan(seat_midi=72, shift=1, opening=4, statements=(18,))
_DEPARTING = LinePlan(family="spun_dialogue", solver="planned", residuals=(), departures=(
    Departure(onset=Fraction(1, 2), reference_midi=50, planned_midi=52, cures=(_CURED, _LEFT)),))
_RESIDUAL = LinePlan(family="spun_dialogue", solver="planned", departures=(),
                     residuals=(Residual(member=_LEFT, blocked_by="lane"),))
_GREEDY = LinePlan(family="spun_suspension", solver="greedy", departures=(), residuals=())


def check_each_window_states_its_plan_departures_and_uncured_members_in_window_order() -> None:
    """A bass-led span (runner v1, principal v0): each window's runner line first, then the principal's lines."""
    windows = {1: {(1, 0): _runner(1, _ROTATED), (2, 0): _runner(2, _TAIL)},
               0: {(1, 0): _principal(1, _DEPARTING), (2, 0): _principal(2, _RESIDUAL)}}
    assert plan_lines(windows=windows, metre=_METRE) == (
        f"plan b1 w0 third+0 s1 9{_DOT}s2 11",
        f"line bar 1 beat 3 v0 G D3 -> L E3 cures metric_parallels bar 1 beat 3 D5/D3 -> E5/E3{_DOT}"
        f"metric_parallels bar 2 beat 3 C5/G3 -> C5/C3",
        "plan b2 w0 tail-1",
        "line metric_parallels bar 2 beat 3 C5/G3 -> C5/C3 uncured: lane",
    )


def check_a_voice_led_entry_states_its_member_and_shift_and_a_greedy_window_states_nothing() -> None:
    """A voice-led bar entered on its fifth an octave up, one statement starting (a develop window's first anchor
    alone reads the same); its greedy principal adds no line."""
    windows = {0: {(3, 0): _runner(3, _ENTERED)}, 1: {(3, 0): _principal(3, _GREEDY)}}
    assert plan_lines(windows=windows, metre=_METRE) == ("plan b3 w0 fifth+1 s1 18",)


def check_a_departure_curing_no_member_says_so_and_no_window_states_no_line() -> None:
    bare = LinePlan(family="spun_dialogue", solver="planned", residuals=(), departures=(
        Departure(onset=Fraction(0), reference_midi=50, planned_midi=48, cures=()),))
    assert plan_lines(windows={1: {(1, 0): _principal(1, bare)}}, metre=_METRE) == (
        "line bar 1 v1 G D3 -> L C3 cures nothing",)
    assert plan_lines(windows={}, metre=_METRE) == ()
