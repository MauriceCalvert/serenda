"""Human-readable episode-material statistics writer (facade over agg + report).

Split out of subject_writer.py under M008. write_stats computes the aggregates
and drives the report emitters in the original order, then writes the file. The
tally logic lives in subject_writer_stats_agg and the section emitters in
subject_writer_stats_report; write_stats is re-exported from the subject_writer
facade.
"""
from fractions import Fraction
from pathlib import Path

from common.domain import CellTables, GeneratedSubjectPair, ResolvedBrief
from subject_generator.subject_writer_stats_agg import (
    _StatsAggregates,
    _compute_aggregates,
)
from subject_generator.subject_writer_stats_report import (
    _emit_cells_section,
    _emit_vertical_section,
)
from subject_generator.subject_writer_stats_tail import (
    _emit_horizontal_section,
    _emit_summary_section,
)
from theory.metre import bar_length as _bar_length


def write_stats(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    tables: CellTables,
    path: Path,
) -> None:
    """Write human-readable episode material statistics."""
    bar: Fraction = _bar_length(metre=pair.metre)
    agg: _StatsAggregates = _compute_aggregates(tables=tables, bar=bar)

    lines: list[str] = []

    _emit_cells_section(lines=lines, tables=tables, pair=pair, brief=brief, bar=bar, agg=agg)
    _emit_vertical_section(lines=lines, tables=tables, agg=agg)
    _emit_horizontal_section(lines=lines, tables=tables, agg=agg)
    _emit_summary_section(lines=lines, tables=tables, agg=agg, bar=bar)

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="ascii")
