"""The RUNNER's window geometry for fill 1 (docs/Tier3_Design/figure_memory.md S3.1, S3.5): one part's spun chord
window as the runner plan reads it, and today's figure in it.

- `RunnerWindow` / `runner_window`: a window's facts -- its span frame (the runner alone: no second voice is read),
  the bar's chord windows, the trajectory seat (`figure_seat`, unshifted), the cell as it spins in the bar (relief
  applied) and the statements STARTING in it (none: a TAIL window, S3.1).
- `rotation` / `first_anchor`: today's kept rungs at the bar's shifted seat in rotation order, and the anchor the
  window's first statement opens on (the rotation's index 0 on a state window, the rosalia's in-compass start on a
  develop one): what the runner plan records of the window (`RunnerPlan`).
- `today_notes`: the window's SOUNDING notes as today's figure builder makes them (`realizer.spun_bar.bar_fig_notes`):
  the cell on the window's seat moved by the bar's shift and opening on the bar's member, the strong-beat snap and
  the weave on an elaborate span, and the tail of a statement begun in an EARLIER window of the bar re-fitted from
  that window's own trajectory seat (the B3 refit).

The builders are the realizer's own executor-layer geometry (A009's allowed direction). Since M1 the runner plan is
their one caller, before any note is rendered; the render emits what the plan holds (figure_memory.md S6).
"""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from types import MappingProxyType

from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_PARALLEL
from common.domain import FigurationSpec, GestureCell, Scoring
from common.domain_line_plan import RawNote
from realizer.spun_bar import bar_fig_notes, bar_raw_figure
from realizer.spun_cell import rotation_anchors
from realizer.spun_elaboration import bar_rhythm_cell
from realizer.spun_weave import figure_position
from realizer.spun_window import SpanFrame, span_frame
from register.chord_window import ChordWindow
from register.support_seat import figure_seat


@dataclass(frozen=True)
class RunnerWindow:
    """One runner window of one part, the facts the runner plan reads."""
    frame: SpanFrame
    part: int
    bar: int
    w: int
    windows: tuple[ChordWindow, ...]
    bar_start: Fraction
    bar_end: Fraction
    base: int                        # the window's trajectory seat (`figure_seat`), a diatonic root position
    cell: GestureCell                # the cell as it spins in this bar
    starts: tuple[Fraction, ...]     # the statements STARTING in the window

    @property
    def bounds(self) -> tuple[Fraction, Fraction]:
        return self.windows[self.w].win_start, self.windows[self.w].win_end

    @property
    def whole(self) -> bool:
        """The window is the whole bar (a bar the harmony does not split)."""
        return self.bounds == (self.bar_start, self.bar_end)


def runner_frame(*, spec: FigurationSpec, scoring: Scoring, metre: tuple[int, int]) -> SpanFrame:
    """The span's frame as fill 1 reads its runner: a parallel span's figure opens on the root for its shadow's sake
    (#0329), every other on the window's own rule."""
    parallel = spec.figure_family == FIGURE_FAMILY_PARALLEL
    return span_frame(spec=spec, scoring=scoring, metre=metre, opens_on_root=parallel)


def runner_window(*, frame: SpanFrame, part: int, bar: int, w: int, windows: tuple[ChordWindow, ...],
                  bar_len: Fraction) -> RunnerWindow:
    spec = frame.spec
    cell = bar_rhythm_cell(cell=frame.cell, bar=bar, relief_bars=spec.relief_bars) if spec.elaborate or spec.relief_bars else frame.cell
    span, start, win = sum(cell.durations, Fraction(0)), (bar - 1) * bar_len, windows[w]
    tiling = (start + j * span for j in range(math.ceil(bar_len / span)))
    return RunnerWindow(frame=frame, part=part, bar=bar, w=w, windows=windows, bar_start=start, bar_end=start + bar_len,
                        base=_trajectory_seat(frame=frame, bar=bar, window=win), cell=cell,
                        starts=tuple(t for t in tiling if win.win_start <= t < win.win_end))


def _trajectory_seat(*, frame: SpanFrame, bar: int, window: ChordWindow) -> int:
    spec = frame.spec
    return figure_seat(slot=window.slot, spec=spec, bar=bar, frame_key=spec.from_key, fig_inst=frame.fig_inst,
                       up=frame.up, down=frame.down)


def seat(rw: RunnerWindow, shift: int) -> int:
    """The window's seat moved *shift* whole octaves (the bar's)."""
    return rw.base + DIATONIC_DEGREE_COUNT * shift


def rotation(rw: RunnerWindow, shift: int, member: int) -> list[int]:
    """Today's kept rungs at the shifted seat, rotated to open on *member* (`rotation_anchors`)."""
    f = rw.frame
    return rotation_anchors(base_pos=seat(rw, shift), up_reach=f.up, down_reach=f.down, inst_low=f.fig_inst.sounding_low,
                            inst_high=f.fig_inst.sounding_high, pos_midi=f.pos_midi, opening_offset=member,
                            slot=rw.windows[rw.w].slot)


def first_anchor(rw: RunnerWindow, shift: int, member: int) -> int:
    """The anchor the window's first statement opens *member* on: the rotation's first, or on a develop span the
    rosalia's in-compass start (its first raw note)."""
    if not rw.frame.spec.spun_develop:
        return rotation(rw, shift, member)[0]
    f = rw.frame
    first = bar_raw_figure(spec=f.spec, cell=f.cell, fig_base=seat(rw, shift), up=f.up, down=f.down,
                           fig_inst=f.fig_inst, bar=rw.bar, bar_start=rw.bar_start, bar_end=rw.bar_end, metre=f.metre,
                           pos_midi=f.pos_midi, opening_offset=member, slot=rw.windows[rw.w].slot,
                           window=None if rw.whole else rw.bounds)[0]
    return figure_position(midi=first[2], degree=first[3], pos_midi=f.pos_midi)


def today_notes(rw: RunnerWindow, shift: int, opening: int, limit: Fraction,
                anchors: tuple[int, ...] | None = None,
                earlier_anchors: Mapping[int, tuple[int, ...] | None] = MappingProxyType({})) -> list[RawNote]:
    """The window's sounding notes as today's figure builder makes them, opening on *opening* at the shifted seat,
    truncated at *limit* -- the barline, or a phrase breath's approach P (stage BR: the builder's own limit, the
    tiling phase staying the barline's; never a trim of built output); the bar's EARLIER windows go to the builder
    with their seats (the bar's shift applied), where a statement crossing into this one began (the B3 refit).
    *anchors* (M1c): the statements' PLANNED anchors in place of today's rotation; *earlier_anchors*: each earlier
    window's (by w), so a statement begun there is re-fitted from its planned anchor (None or absent: today's)."""
    f, here = rw.frame, rw.windows[rw.w]
    notes = bar_fig_notes(
        spec=f.spec, cell=f.cell, fig_base=seat(rw, shift), up=f.up, down=f.down, fig_inst=f.fig_inst, bar=rw.bar,
        bar_start=rw.bar_start, bar_end=limit, metre=f.metre, pos_midi=f.pos_midi, opening_offset=opening,
        figure_below=not f.texture.runner_above, slot=here.slot, window=None if rw.whole else rw.bounds,
        earlier=tuple((win, _trajectory_seat(frame=f, bar=rw.bar, window=win) + DIATONIC_DEGREE_COUNT * shift,
                       earlier_anchors.get(k)) for k, win in enumerate(rw.windows) if win.win_end <= here.win_start),
        anchors=anchors)
    assert all(o + d <= limit for o, d, _m, _g in notes), (
        f"bar {rw.bar} window {rw.w}: the figure builder left a note past its limit {limit}: {notes}")
    return notes
