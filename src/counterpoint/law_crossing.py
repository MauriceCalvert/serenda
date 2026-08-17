# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""voice_crossing as a realised-grid hard constraint (design S4).

`_check_voice_crossing`: the lower-index voice sounding below the higher for a run of at
least half a bar. On the gapless grid the run length in whole-note units equals exactly
(#consecutive crossed cells) * unit -- because the run ends precisely when a voice
re-attacks to un-cross, so `min(end_a, end_b)` at the last crossed cell is that cell's
end (proof in design S5 / the module history). So the detector's `run >= bar/2` is
`#crossed cells >= ceil((bar/2)/unit)`: forbid that many consecutive crossed cells.

Hard for a subject (the whole-piece "warning" tiering does not apply). The invertibility
modes additionally forbid ALL crossing (a bounded-interval constraint, invertibility.py).
"""

import math

from ortools.sat.python import cp_model

from common.constants import VOICE_CROSSING_MIN_BAR_FRACTION
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def crossing_run_threshold(gm: GridModel) -> int:
    """Consecutive crossed cells that make a persistent-crossing fault."""
    min_span = gm.frame.bar_length * VOICE_CROSSING_MIN_BAR_FRACTION
    return math.ceil(min_span / gm.geom.unit)


def add_voice_crossing(gm: GridModel, vt: Verticals) -> None:
    """No run of `threshold` consecutive crossed cells (persistent crossing)."""
    m: cp_model.CpModel = gm.model
    thresh: int = crossing_run_threshold(gm=gm)
    for c in range(gm.n_cells - thresh + 1):
        m.add_bool_or([vt.crossed[c + i].negated() for i in range(thresh)])
