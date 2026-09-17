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
from ortools.sat.python import cp_model

from counterpoint.counterpoint_spelling import POS_SCAN_HI, POS_SCAN_LO
from counterpoint.model_grid import GridModel


def add_line_span(gm: GridModel, v: int, bound: int) -> None:
    """Voice *v*'s diatonic span over the frame is at most *bound* steps."""
    assert 0 <= v < gm.n_voices, f"voice {v} is not in a {gm.n_voices}-voice model"
    assert isinstance(bound, int) and bound >= 0, f"a span bound is a non-negative step count, got {bound!r}"
    m: cp_model.CpModel = gm.model
    top: cp_model.IntVar = m.new_int_var(POS_SCAN_LO, POS_SCAN_HI, f"span_top_{v}")
    bottom: cp_model.IntVar = m.new_int_var(POS_SCAN_LO, POS_SCAN_HI, f"span_bottom_{v}")
    m.add_max_equality(top, gm.pos[v])
    m.add_min_equality(bottom, gm.pos[v])
    m.add(top - bottom <= bound)
