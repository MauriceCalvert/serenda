"""Statistics aggregation for the subject-writer report.

Split out of subject_writer_stats.py under M008 (module-size). Holds the frozen
aggregate bundle and the single-pass tally over the cell tables; the report
emitters consume the result.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import CellTables


@dataclass(frozen=True)
class _StatsAggregates:
    """Pre-computed tallies for the statistics report."""
    n_cells: int
    n_vert: int
    n_horiz: int
    total_clean: int
    by_source: dict[str, int]
    by_transform: dict[str, int]
    by_zone: dict[str, int]
    dur_vals: list[float]
    t_dist: dict[int, int]


def _compute_aggregates(*, tables: CellTables, bar: Fraction) -> _StatsAggregates:
    """Tally cells, vertical/horizontal counts, clean totals, and distributions."""
    n_cells: int = len(tables.cells)
    n_vert: int = len(tables.vertical)
    n_horiz: int = len(tables.horizontal)
    total_clean: int = sum(
        sum(len(e.clean_offsets) for e in elist)
        for elist in tables.vertical.values()
    )

    by_source: dict[str, int] = {}
    by_transform: dict[str, int] = {}
    by_zone: dict[str, int] = {}
    dur_vals: list[float] = []
    for c in tables.cells:
        by_source[c.source] = by_source.get(c.source, 0) + 1
        by_transform[c.transform] = by_transform.get(c.transform, 0) + 1
        by_zone[c.source_zone] = by_zone.get(c.source_zone, 0) + 1
        dur_vals.append(float(sum(c.durations) / bar))

    t_dist: dict[int, int] = {}
    for elist in tables.vertical.values():
        for e in elist:
            t_dist[e.transposition] = t_dist.get(e.transposition, 0) + len(e.clean_offsets)

    return _StatsAggregates(
        n_cells=n_cells, n_vert=n_vert, n_horiz=n_horiz, total_clean=total_clean,
        by_source=by_source, by_transform=by_transform, by_zone=by_zone,
        dur_vals=dur_vals, t_dist=t_dist,
    )
