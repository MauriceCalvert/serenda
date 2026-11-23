"""The RAW notes of planned runner statements (stage M1c; docs/Tier3_Design/figure_memory.md S3.1 "Geometry", S3.2
"The seam"): what LINE prices a candidate by -- the statements on their PLANNED anchors (relief applied, no snap, no
weave), built by the one figure builder (`realizer.spun_bar.bar_raw_figure`, design A2 S2: one geometry), and the last
statement's literal continuation into the bar's LATER chord windows re-fitted onto each window's chord by the
realizer's own refit (`realizer.spun_refit.refit_tail`, the B3 refit), without its snap.

The bar's shift moves every window's seat alike (R14), so a continuation is seated as the window it spills into.
A develop window is not built here: it is one node opened by member and shift (`spun_runner_line.heads`).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain_line_plan import RawNote
from planner.spun_runner_geometry import RunnerWindow, seat
from realizer.spun_bar import bar_raw_figure, entry_opening
from register.chord_snap import chord_snap_offsets
from realizer.spun_refit import refit_tail


def _raw(rw: RunnerWindow, shift: int, window: tuple[Fraction, Fraction], anchors: tuple[int, ...]) -> list[RawNote]:
    f = rw.frame
    return bar_raw_figure(
        spec=f.spec, cell=f.cell, fig_base=seat(rw, shift), up=f.up, down=f.down, fig_inst=f.fig_inst, bar=rw.bar,
        bar_start=rw.bar_start, bar_end=rw.bar_end, metre=f.metre, pos_midi=f.pos_midi, slot=rw.windows[rw.w].slot,
        opening_offset=entry_opening(runner_is_foundation=f.runner_is_foundation, opens_on_root=False, member=None),
        window=window, anchors=anchors)


def node_raw(*, bar_rws: tuple[RunnerWindow, ...], w: int, shift: int, starts: tuple[Fraction, ...],
             anchors: tuple[int, ...]) -> tuple[RawNote, ...]:
    """The RAW notes of the statements at *starts* of window *w* on *anchors* (one each, in order), the last one's
    continuation into the bar's later windows re-fitted there."""
    rw = bar_rws[w]
    assert rw.frame.spec.spun_develop is None and len(starts) == len(anchors) and starts, (
        f"runner v{rw.part} bar {rw.bar} w{w}: node_raw builds a state window's statements, one planned anchor each "
        f"(starts {starts}, anchors {anchors})")
    stmt_end: Fraction = min(starts[-1] + sum(rw.cell.durations, Fraction(0)), rw.bar_end)
    own = _raw(rw, shift, (starts[0], min(stmt_end, rw.bounds[1])), anchors)
    whole_last = _raw(rw, shift, (starts[-1], stmt_end), anchors[-1:])
    spill: list[RawNote] = []
    for later in (lw for lw in bar_rws[w + 1:] if lw.bounds[0] < stmt_end):
        f, lo, hi = later.frame, later.bounds[0], min(later.bounds[1], stmt_end)
        base = seat(later, shift)
        spill += refit_tail(
            literal=[n for n in whole_last if lo <= n[0] < hi], cell=rw.cell, stmt_start=starts[-1],
            bar_start=rw.bar_start, base_pos=base, snap_offsets=None, metre=f.metre, pos_midi=f.pos_midi,
            chord_offsets=chord_snap_offsets(slot=later.windows[later.w].slot, base_pos=base, pos_midi=f.pos_midi),
            inst_low=f.fig_inst.sounding_low, inst_high=f.fig_inst.sounding_high)
    return tuple(sorted(own + spill))
