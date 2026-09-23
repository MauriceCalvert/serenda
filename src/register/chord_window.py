"""The sub-bar chord window -- the socket's harmonic grain (line_engine_socket.md S5).

The socket's grain is the CHORD WINDOW, not the whole bar. `bar_windows` yields a slot
SEQUENCE per bar (the chord windows), clipped to the bar and agreeing with the piece
`HarmonicGrid`. A length-1 sequence is exactly today's pedal-GATHER (one slot per bar), so
the existing single-slot path (`_bar_base_positions`) is the degenerate case -- confirmed by
the substrate audit (`register.span_frame._bar_base_positions` returns one slot per bar today).
The spun orchestrator (`spun_gesture.render_spun_span`) walks these windows too: one per bar on
a bar-clock piece, two where the half-bar clock splits a bar (prelude break plan B3).

Within one window a voice is WHOLLY runner or WHOLLY follower, so a mid-bar carrier flip falls
BETWEEN windows and the runner contract applies per window unchanged. `pack_runs` is
duration-agnostic and threads an absolute onset cursor, so a mid-bar window tiles into runs and
`is_strong_beat_onset` stays correct against the true bar.

Moved from `realizer/realize_window.py` at prelude_voices.md S10, S1.0 C10 (RQ11), beside the shared
pair seat (`register.support_seat`): the planner's register script is to seat each window too
(S1.0 C12), and a plan-side reader may not import the realizer.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot


@dataclass(frozen=True)
class ChordWindow:
    """One chord window inside a bar: the slot's span clipped to the bar (S5). `win_start`/
    `win_end` are absolute whole-note onsets; `slot` is the harmony sounding across the window."""
    win_start: Fraction
    win_end:   Fraction
    slot:      HarmonicSlot

    def __post_init__(self) -> None:
        assert self.win_end > self.win_start, (
            f"chord window [{self.win_start}, {self.win_end}) is empty or reversed -- a window "
            f"must cover a positive span"
        )


def bar_windows(*, bar: int, bar_length: Fraction, grid: HarmonicGrid) -> tuple[ChordWindow, ...]:
    """The chord windows of 1-based *bar*: every grid slot overlapping [bar_start, bar_end),
    clipped to the bar (S5). One slot spanning the whole bar yields a length-1 sequence (today's
    single-slot path); a bar the harmony changes mid-way yields the sub-bar sequence."""
    bar_start: Fraction = (bar - 1) * bar_length
    bar_end: Fraction = bar * bar_length
    windows: list[ChordWindow] = []
    for slot in grid.slots:
        win_start: Fraction = max(slot.start, bar_start)
        win_end: Fraction = min(slot.end, bar_end)
        if win_end <= win_start:
            continue
        windows.append(ChordWindow(win_start=win_start, win_end=win_end, slot=slot))
    assert windows, (
        f"bar {bar} [{bar_start}, {bar_end}) is covered by no harmonic-grid slot -- the grid "
        f"must cover every bar (fix the grid builder, not the window)"
    )
    return tuple(windows)
