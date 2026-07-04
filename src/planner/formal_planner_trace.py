"""Harmony-grid trace helper for formal_planner.plan.

Extracted from formal_planner so `plan` stays under the M008 function cap;
this is the per-slot L2h harmony trace, a pure side-effecting pass over the
grid that reads only the grid, the bar length, and the tracer.
"""

import logging
from fractions import Fraction

from common.domain import HarmonicGrid
from tracer import Tracer

_logger: logging.Logger = logging.getLogger(__name__)


def trace_harmonic_grid(
    *,
    harmonic_grid: HarmonicGrid,
    bar_length: Fraction,
    tracer: Tracer,
) -> None:
    """Emit one L2h decision line per grid slot (bar/beat/key/numeral/function)."""
    for s in harmonic_grid.slots:
        bar_no: int = int(s.start / bar_length) + 1
        beat_tag: str = "" if s.start % bar_length == 0 else ".5"
        prep_tag: str = " prep" if s.is_dominant_prep else ""
        tracer.trace_decision(
            f"L2h Harmony bar {bar_no}{beat_tag} {s.local_key} "
            f"{s.numeral} {s.function}{prep_tag}"
        )
