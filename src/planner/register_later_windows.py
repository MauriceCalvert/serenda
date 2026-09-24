"""The principal's LATER-window seats of a split bar (prelude_voices.md S4.3 RegisterScript, S10 C12).

A bar the half-bar clock splits (prelude_break_plan.md S5.3 B3) sounds two chords, and the render re-seats
the spun pair in each chord window (`realizer.spun_gesture._seat` -> `register.support_seat.pair_seats`):
the support takes the octave that clears the figure's root in THAT window, aimed at the bar's one walk
seat. The script held the bar's first window only, so the principal's second seat was the render's
decision alone. It is derived here by the render's own arithmetic (`pair_seats_at`, A007) and stated on
the script as window w >= 1: the target is the support root the render will seat, the bounds the bar's
first window's. `register_lanes` stamps it as the window's derived lane, which the render seats from
(S1.0 C14); nothing JUDGES it at S1.0 -- validators and the ledger read w=0 -- and S1.3 judges it. Both `solve_register_script` and the ladder attach it, each from its own solved w=0.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_register import BarWindow, RegisterScript
from common.voice_layout import from_scoring
from register.chord_window import bar_windows
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi
from register.span_frame import SpanRoles, span_roles
from register.support_seat import pair_seats_at


def with_later_windows(*, script: RegisterScript, figurations: list[FigurationSpec],
                       grid: HarmonicGrid | None, scoring: Scoring, bar_length: Fraction) -> RegisterScript:
    """*script* with every split spun bar's later principal windows. A None *grid* adds none: no production
    caller passes one today (`plan.harmonic_grid` is never None); it is kept for the imitative chain's entry
    seat (register-authority S4/W5), which will solve before its grid exists and has no spun bars."""
    if grid is None:
        return script
    layout = from_scoring(scoring=scoring)
    later: dict[tuple[int, int, int], BarWindow] = {}
    for spec in figurations:
        if spec.spun_cell is None:
            continue
        later.update(_span_later(script=script, spec=spec, roles=span_roles(spec=spec, layout=layout),
                                 grid=grid, scoring=scoring, bar_length=bar_length))
    return replace(script, later=later)


def _span_later(*, script: RegisterScript, spec: FigurationSpec, roles: SpanRoles, grid: HarmonicGrid,
                scoring: Scoring, bar_length: Fraction) -> dict[tuple[int, int, int], BarWindow]:
    """One spun span's later windows: in each split bar the principal (the walk voice) has a first
    window, the support root the render seats in each later chord window, aimed at that first seat."""
    up, down = cell_reach(spec.spun_cell.intervals)
    walk = roles.walk_voice
    total_bars = len(script.bars[walk])
    out: dict[tuple[int, int, int], BarWindow] = {}
    for bar in range(max(spec.start_bar, 1), min(spec.start_bar + spec.bars, total_bars + 1)):
        windows = bar_windows(bar=bar, bar_length=bar_length, grid=grid)
        first = script.window(voice=walk, bar=bar, bar_length=bar_length, onset=(bar - 1) * bar_length)
        if len(windows) == 1 or first is None:
            continue
        for w, window in enumerate(windows[1:], start=1):
            _fig, sup = pair_seats_at(slot=window.slot, spec=spec, bar=bar, roles=roles, frame_key=spec.from_key,
                                      fig_inst=scoring.assignments[roles.fig_voice],
                                      sup_inst=scoring.assignments[walk], up=up, down=down,
                                      sup_target=first.target)
            out[(walk, bar, w)] = BarWindow(target=key_pos_midi(spec.from_key)(sup), lo=first.lo, hi=first.hi)
    return out
