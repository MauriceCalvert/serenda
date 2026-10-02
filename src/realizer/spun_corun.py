"""The CO-RUNNER's notes in one chord window (stage A3b, `output/nvoice_parts/a3b/design.md` S3.6): the runner's own
figure builder (`realizer.spun_bar.bar_fig_notes`) with the chosen DERIVATION of the head, on the co-runner's
instrument, at its planned seat.

What differs from the runner's call, and why:
- the cell is the derivation (`inv`, `run+`, `run-`), its reach its own (`register.seat_window.cell_reach`);
- the instrument is the co-runner's (the span's principal, `SpanFrame.sup_inst`), the side the other one (*figure_below*
  is the runner above);
- `opening_offset` 0: every statement opens on its window's root (the root pin BAR_START, design S3.3);
- the spec's `spun_develop` None: a co-run never marches a rosalia -- it states its derivation in place;
- the spec's `relief_bars` the co-runner's WALK bars (the pace's F bars): a walk is the engine's relief rhythm, every
  duration doubled (`spun_elaboration.bar_rhythm_cell`), so the span must be `elaborate`;
- the bar's EARLIER windows go to the builder at their co-run seats (*seats*), where a statement crossing into this
  window began (the B3 refit), and the notes stop at *limit* (the barline, or a breath's approach): the builder's own
  limit, never a trim.

Executor-layer geometry (A009's allowed direction); deterministic, no RNG.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import GestureCell
from common.domain_line_plan import RawNote
from realizer.spun_bar import bar_fig_notes
from realizer.spun_window import SpanFrame
from register.chord_window import ChordWindow
from register.seat_window import cell_reach

_ROOT_OPENING: int = 0


def corun_window_notes(*, frame: SpanFrame, bar: int, bar_span: tuple[Fraction, Fraction],
                       windows: tuple[ChordWindow, ...], w: int, cell: GestureCell, seats: tuple[int, ...],
                       walk: frozenset[int], limit: Fraction) -> list[RawNote]:
    """The co-run's notes in chord window *w* of *bar* (module docstring); *seats*: each window's planned co-run seat,
    a diatonic root position (`spun_window.window_support_seat`)."""
    assert frame.spec.elaborate and len(seats) == len(windows) and bar_span[0] < limit <= bar_span[1], (
        f"bar {bar} window {w}: a co-run walks by the relief rhythm (an elaborate span), one seat per chord window "
        f"({len(seats)} for {len(windows)}) and a limit inside the bar ({limit} in {bar_span})")
    spec = replace(frame.spec, spun_develop=None, relief_bars=walk)
    up, down = cell_reach(cell.intervals)
    here: ChordWindow = windows[w]
    whole: bool = (here.win_start, here.win_end) == bar_span
    notes: list[RawNote] = bar_fig_notes(
        spec=spec, cell=cell, fig_base=seats[w], up=up, down=down, fig_inst=frame.sup_inst, bar=bar,
        bar_start=bar_span[0], bar_end=limit, metre=frame.metre, pos_midi=frame.pos_midi, opening_offset=_ROOT_OPENING,
        figure_below=frame.texture.runner_above, slot=here.slot, window=None if whole else (here.win_start, here.win_end),
        earlier=tuple((win, seats[i], None) for i, win in enumerate(windows) if win.win_end <= here.win_start))
    assert all(o + d <= limit for o, d, _m, _g in notes), (
        f"bar {bar} window {w}: the co-run builder left a note past its limit {limit}: {notes}")
    return notes
