"""Tail report-section emitters for the subject-writer statistics file.

Split out of subject_writer_stats_report.py under M008 (module-size). The
horizontal-table and summary emitters move here verbatim; each APPENDS its lines
to the shared list in the original order so the report bytes are unchanged.
"""
from fractions import Fraction
from typing import TYPE_CHECKING

from common.domain import CellTables
from midi.subject_writer_stats_agg import _StatsAggregates

if TYPE_CHECKING:
    # ``Cell`` is used only in local-variable annotations below (never evaluated
    # at runtime), so the import is TYPE_CHECKING-only -- the shared writer must
    # not pull the OLD cell catalogue (retirement Phase 2).
    from subject_generator.cells import Cell

# Best-successors list cap (report presentation only; identical to pre-split code).
_TOP_SUCCESSORS: int = 3


def _emit_horizontal_section(*, lines: list[str], tables: CellTables, agg: _StatsAggregates) -> None:
    """HORIZONTAL TABLE block and the best successors per cell."""
    _w = lines.append
    _w("HORIZONTAL TABLE (chaining)")
    _w("===========================")
    _w("Can cell j follow cell i in the same voice without a melodic lurch?")
    _w("Ordered pairs: (i -> j) measures the step distance from the last")
    _w("degree of cell i to the first degree of cell j. Smoothness 1.0 =")
    _w("step connection, 0.67 = small leap, < 0.5 = excluded.")
    _w("")
    _w(f"  Chains stored: {agg.n_horiz} (of {agg.n_cells * (agg.n_cells - 1)} ordered pairs)")
    _w("")

    # Per-cell best successors
    by_from: dict[int, list[tuple[int, float]]] = {}
    for (fi, ti), smooth in tables.horizontal.items():
        by_from.setdefault(fi, []).append((ti, smooth))
    _w("  Best 3 successors per cell:")
    for fi in sorted(by_from):
        top: list[tuple[int, float]] = sorted(by_from[fi], key=lambda x: x[1], reverse=True)[:_TOP_SUCCESSORS]
        parts: list[str] = [f"{ti}({s:.0%})" for ti, s in top]
        _w(f"    {fi:2d} -> {', '.join(parts)}")
    _w("")


def _emit_summary_section(*, lines: list[str], tables: CellTables, agg: _StatsAggregates, bar: Fraction) -> None:
    """SUMMARY block with episode-fit counts and the best pair."""
    _w = lines.append
    _w("SUMMARY")
    _w("=======")
    _w(f"  Episode-fit cells: {len(tables.episode_fit_cells)}/{agg.n_cells}")
    _w(f"    (cells appearing in at least one clean vertical pair)")
    _w(f"  Multi-voice: pairwise data only. Whether 3+ cells can sound")
    _w(f"    simultaneously depends on entry-time assignment (planner's job).")
    _w(f"    The vertical table proves pairwise compatibility; the planner")
    _w(f"    must search over entry times to find N-voice configurations.")
    bp_a: int = tables.best_pair[0]
    bp_b: int = tables.best_pair[1]
    _w(f"  Best pair: [{bp_a}, {bp_b}] with {tables.best_pair_clean_count} clean entries")
    if bp_a < agg.n_cells and bp_b < agg.n_cells:
        ca: Cell = tables.cells[bp_a]
        cb: Cell = tables.cells[bp_b]
        _w(f"    cell {bp_a}: {list(ca.degrees)} ({ca.source}/{ca.transform}, {float(sum(ca.durations)/bar):.1f} bars)")
        _w(f"    cell {bp_b}: {list(cb.degrees)} ({cb.source}/{cb.transform}, {float(sum(cb.durations)/bar):.1f} bars)")
