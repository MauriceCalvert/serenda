# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""voice_crossing as a realised-grid hard constraint (design S4).

`checker.piece_checker_crossing.voice_crossing_faults` as a subject's scoring-free check reads it
(`pair_scope.PAIR_DEFAULT`, line 0 over line 1): the lower-index voice sounding below the higher. Since the operator
ruling of 2026-08-22 (VOICE_CROSSING_MIN_BAR_FRACTION = 0) ANY unplanned crossing is a fault,
so the subject solve forbids ANY crossed cell (crossing_run_threshold floors at 1). On the
gapless grid a run's length in whole-note units equals (#consecutive crossed cells) * unit --
the run ends precisely when a voice re-attacks to un-cross, so `min(end_a, end_b)` at the last
crossed cell is that cell's end (proof in design S5 / the module history). With a non-zero
fraction the detector's `run >= bar*fraction` would be `#crossed cells >= ceil((bar*fraction)/
unit)`; at fraction 0 that ceil is 0 and the floor of 1 forbids every crossed cell.

Hard for a subject (the whole-piece tiering, now an ERROR, is stricter still). The
invertibility modes have always forbidden ALL crossing (a bounded-interval constraint,
invertibility.py); the base subject law now matches them.
"""

import math

from ortools.sat.python import cp_model

from common.constants import VOICE_CROSSING_MIN_BAR_FRACTION
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def crossing_run_threshold(gm: GridModel) -> int:
    """Consecutive crossed cells that make a persistent-crossing fault.

    Clamped to a floor of 1: VOICE_CROSSING_MIN_BAR_FRACTION is now 0 (any unplanned
    crossing is illegal, operator ruling 2026-08-22), which makes min_span 0 and the raw
    ceil 0. A threshold of 0 would emit an EMPTY `add_bool_or([])` in add_voice_crossing --
    an always-false clause that makes every solve infeasible. A fraction of 0 means "no
    crossed cell at all", which is exactly a threshold of 1 (forbid any run of one crossed
    cell). So the floor is the correct reading of the ruling, not a workaround."""
    min_span = gm.frame.bar_length * VOICE_CROSSING_MIN_BAR_FRACTION
    return max(1, math.ceil(min_span / gm.geom.unit))


def add_voice_crossing(gm: GridModel, vt: Verticals) -> None:
    """No run of `threshold` consecutive crossed cells (persistent crossing)."""
    m: cp_model.CpModel = gm.model
    thresh: int = crossing_run_threshold(gm=gm)
    for c in range(gm.n_cells - thresh + 1):
        m.add_bool_or([vt.crossed[c + i].negated() for i in range(thresh)])
