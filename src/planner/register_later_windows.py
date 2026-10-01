"""The principal's LATER-window seats of a split bar (prelude_voices.md S4.3 RegisterScript, S10 C12).

A bar the half-bar clock splits (prelude_break_plan.md S5.3 B3) sounds two chords, and fill 2 seats the
support in each chord window (`realizer.spun_window.window_support_seat` ->
`register.support_seat.planned_support_seat`): the support takes the octave that clears the figure's PLANNED root in
THAT window, aimed at the bar's one walk seat. The script held the bar's first window only, so the principal's second
seat was the seat rule's decision alone. It is derived here by the seat rule's own arithmetic
(`planned_support_seat_at`, A007) and stated on the script as window w >= 1: the target is the support root fill 2
will seat, the bounds the bar's first window's. `register_lanes` stamps it as the window's derived lane, which fill 2
seats from (S1.0 C14); nothing JUDGES it at S1.0 -- validators and the ledger read w=0 -- and S1.3 judges it. Both
`solve_register_script` and the ladder attach it, each from its own solved w=0. The figure root that seat clears is
window w's planned root on the line-plan door, its bar's shift included (figure_memory.md S3.4).
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_register import BarWindow, RegisterScript
from register.chord_window import bar_windows
from register.skeleton import key_pos_midi
from register.span_frame import texture_of
from register.support_seat import planned_support_seat_at


def with_later_windows(*, script: RegisterScript, figurations: list[FigurationSpec],
                       grid: HarmonicGrid | None, scoring: Scoring, bar_length: Fraction) -> RegisterScript:
    """*script* with every split spun bar's later principal windows. A None *grid* adds none: no production
    caller passes one today (`plan.harmonic_grid` is never None); it is kept for the imitative chain's entry
    seat (register-authority S4/W5), which will solve before its grid exists and has no spun bars."""
    if grid is None:
        return script
    later: dict[tuple[int, int, int], BarWindow] = {}
    for spec in figurations:
        if spec.spun_cell is None:
            continue
        later.update(_span_later(script=script, spec=spec, grid=grid, scoring=scoring, bar_length=bar_length))
    return replace(script, later=later)


def _span_later(*, script: RegisterScript, spec: FigurationSpec, grid: HarmonicGrid,
                scoring: Scoring, bar_length: Fraction) -> dict[tuple[int, int, int], BarWindow]:
    """One spun span's later windows: in each split bar the principal (the walk voice, the span's planned
    texture's, `span_frame.texture_of`) has a first window, the support root the render seats in each later
    chord window, aimed at that first seat."""
    walk = texture_of(spec=spec).principal
    total_bars = len(script.bars[walk])
    out: dict[tuple[int, int, int], BarWindow] = {}
    for bar in range(max(spec.start_bar, 1), min(spec.start_bar + spec.bars, total_bars + 1)):
        windows = bar_windows(bar=bar, bar_length=bar_length, grid=grid)
        first = script.window(voice=walk, bar=bar, bar_length=bar_length, onset=(bar - 1) * bar_length)
        if len(windows) == 1 or first is None:
            continue
        for w, window in enumerate(windows[1:], start=1):
            sup = planned_support_seat_at(slot=window.slot, spec=spec, bar=bar, w=w, frame_key=spec.from_key,
                                          sup_inst=scoring.assignments[walk], sup_target=first.target)
            out[(walk, bar, w)] = BarWindow(target=key_pos_midi(spec.from_key)(sup), lo=first.lo, hi=first.hi)
    return out
