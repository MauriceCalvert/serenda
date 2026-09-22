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
    """Emit one L2h decision line per grid slot (bar/in-bar offset/key/numeral/function), tagged
    ` prep` on a dominant-prep slot and ` seam=<grade>` on a slot a W3 seam grade stamped, so the
    grid can be checked against the L1 SeamGrades draw.

    A slot that does not start on a barline is tagged with its exact offset into the bar, in whole
    notes (`bar 20+1/4` is beat 2 of a 3/4 bar): cadence slots start where the stamped template's
    bass moves (#0393), not only at the half bar, so a fixed `.5` tag would misreport them."""
    for s in harmonic_grid.slots:
        bar_no: int = int(s.start / bar_length) + 1
        offset: Fraction = s.start % bar_length
        beat_tag: str = "" if offset == 0 else f"+{offset}"
        prep_tag: str = " prep" if s.is_dominant_prep else ""
        seam_tag: str = f" seam={s.seam_grade}" if s.seam_grade else ""
        tracer.trace_decision(
            f"L2h Harmony bar {bar_no}{beat_tag} {s.local_key} "
            f"{s.numeral} {s.function}{prep_tag}{seam_tag}"
        )
