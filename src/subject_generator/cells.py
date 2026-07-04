"""Cell catalogue: extraction, deduplication, fragment yield, sequenceability.

Facade module: the public surface is assembled from cohesive siblings --
value types + chain thresholds in ``cells_types``, catalogue construction in
``cells_extract``, and two-voice pairing/scoring in ``cells_pairing``.  Every
name below stays importable from ``subject_generator.cells`` unchanged.
"""

from subject_generator.cells_types import (
    BOUNDARY_SMOOTHNESS_MIN,
    COMPLEMENTARITY_MIN_FRACTION,
    Cell,
    CellCatalogue,
)
from subject_generator.cells_extract import build_cell_catalogue
from subject_generator.cells_pairing import (
    count_fragment_yield,
    score_pair_sequenceability,
)

__all__ = [
    "BOUNDARY_SMOOTHNESS_MIN",
    "COMPLEMENTARITY_MIN_FRACTION",
    "Cell",
    "CellCatalogue",
    "build_cell_catalogue",
    "count_fragment_yield",
    "score_pair_sequenceability",
]
