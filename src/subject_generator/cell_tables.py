"""Cell table building: vertical compatibility + horizontal chaining for episode cells."""

import logging
from fractions import Fraction

from common.domain import CellTables
from subject_generator.cells import Cell
from theory.sg_constants import CELL_TABLE_MAX_CELLS

from subject_generator.cell_tables_cell_selection import select_diverse_cells
from subject_generator.cell_tables_tick_geometry import prepare_tick_geometry
from subject_generator.cell_tables_pair_tables import (
    build_horizontal_table,
    build_vertical_table,
    summarise_vertical,
)

__all__ = ["build_cell_tables"]


_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def build_cell_tables(
    cells: list[Cell],
    inversion_distances: list[int],
    metre: tuple[int, int],
    bar_length: Fraction,
) -> CellTables:
    """Build vertical compatibility + horizontal chaining tables for episode cells."""
    from theory.harmony import combined_safe_intervals
    safe_set: frozenset[int] = combined_safe_intervals(distances=inversion_distances)

    # Cap cell count for O(n^2) scalability.
    if len(cells) > CELL_TABLE_MAX_CELLS:
        cells = select_diverse_cells(cells=cells, cap=CELL_TABLE_MAX_CELLS)
    n: int = len(cells)

    geom = prepare_tick_geometry(cells=cells, metre=metre, bar_length=bar_length)

    vertical = build_vertical_table(cells=cells, geom=geom, safe_set=safe_set)
    horizontal = build_horizontal_table(cells=cells)
    summary = summarise_vertical(vertical=vertical, horizontal=horizontal, n=n)

    return CellTables(
        cells=tuple(cells),
        vertical=vertical,
        horizontal=horizontal,
        episode_fit_cells=frozenset(summary.fit_cells),
        best_pair=summary.best_pair,
        best_pair_clean_count=summary.best_count,
    )
