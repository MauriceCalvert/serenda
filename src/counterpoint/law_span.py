"""The countersubject SPAN law as a CP-SAT constraint (counterpoint_solver_legal_set.md sec 20).

A solved countersubject keeps its diatonic compass within the bound its solve drew from Bach's
countersubject spans (`span_draw.draw_span_bound`): the highest diatonic position the voice sounds
minus the lowest is at most *bound*. `gm.pos` carries through held cells, so the extremes over every
cell are the extremes over the line's notes -- the same `max(pitch level) - min(pitch level)` the
sweep gates measure on the exported row.

This is the only thing that holds a countersubject's compass. Before it, the solve's pitch domain was
a pair of harpsichord hands and the per-attack objective's run-continuity reward carried a line down
to the floor of its hand (the 3-voice frame's CS2: median span 14, Bach's never above 10).
"""
from fractions import Fraction

from ortools.sat.python import cp_model

from counterpoint.counterpoint_spelling import POS_SCAN_HI, POS_SCAN_LO
from counterpoint.model_grid import GridModel
from counterpoint.span_windows import SpanWindow


def add_line_span(gm: GridModel, v: int, bound: int, cells: range | None = None, tag: str = "") -> None:
    """Voice *v*'s diatonic span over *cells* (default: the whole frame) is at most *bound* steps."""
    assert 0 <= v < gm.n_voices, f"voice {v} is not in a {gm.n_voices}-voice model"
    assert isinstance(bound, int) and bound >= 0, f"a span bound is a non-negative step count, got {bound!r}"
    span: list[cp_model.IntVar] = gm.pos[v] if cells is None else [gm.pos[v][c] for c in cells]
    assert span, f"a span window over no cell of voice {v} constrains nothing"
    m: cp_model.CpModel = gm.model
    top: cp_model.IntVar = m.new_int_var(POS_SCAN_LO, POS_SCAN_HI, f"span_top_{v}{tag}")
    bottom: cp_model.IntVar = m.new_int_var(POS_SCAN_LO, POS_SCAN_HI, f"span_bottom_{v}{tag}")
    m.add_max_equality(top, span)
    m.add_min_equality(bottom, span)
    m.add(top - bottom <= bound)


def add_span_windows(gm: GridModel, v: int, windows: tuple[SpanWindow, ...]) -> None:
    """Voice *v* keeps each window's span (`span_windows`): one window is the whole line, posted exactly as
    `add_line_span` always posted it; a long import's windows each bound the cells whose onsets fall inside them."""
    assert windows, "a countersubject keeps at least one span window"
    if len(windows) == 1:
        add_line_span(gm=gm, v=v, bound=windows[0].bound)
        return
    unit: Fraction = gm.geom.unit
    for i, w in enumerate(windows):
        lo, hi = w.start / unit, w.end / unit  # lawcheck: L028 time over the grid's time unit, a same-unit coordinate conversion
        assert lo.denominator == 1 and hi.denominator == 1, f"span window {w} is off the {unit} grid"
        add_line_span(gm=gm, v=v, bound=w.bound, cells=range(int(lo), min(int(hi), gm.n_cells)), tag=f"_w{i}")
