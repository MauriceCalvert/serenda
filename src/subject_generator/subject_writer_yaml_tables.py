"""Cell-table emitters for the subject-writer YAML output.

Split out of subject_writer_yaml.py under M008 (module-size). The episode-cell,
chaining, vertical, and summary emitters move here verbatim; each APPENDS its
lines to the shared list in the original order so the file bytes are unchanged.
"""
from common.domain import CellTables


def _emit_episode_cells(*, lines: list[str], tables: CellTables) -> None:
    """Full episode-cell data for the planner."""
    _w = lines.append
    _w("episode_cells:")
    for idx, cell in enumerate(tables.cells):
        _w(f"  - id: {idx}")
        _w(f"    degrees: {list(cell.degrees)}")
        _w(f"    durations: {[str(d) for d in cell.durations]}")
        _w(f"    source: {cell.source}")
        _w(f"    zone: {cell.source_zone}")
        _w(f"    transform: {cell.transform}")
    _w("")


def _emit_chaining(*, lines: list[str], tables: CellTables) -> None:
    """Horizontal chaining table (every ordered pair above the smoothness threshold)."""
    _w = lines.append
    _w("chaining:")
    for (fi, ti), smooth in sorted(tables.horizontal.items()):
        _w(f"  - [{fi}, {ti}, {smooth:.2f}]")
    _w("")


def _emit_vertical(*, lines: list[str], tables: CellTables) -> None:
    """Vertical compatibility (every pair, every transposition, every clean offset)."""
    _w = lines.append
    _w("vertical:")
    for (ci, cj), entries in sorted(tables.vertical.items()):
        for entry in entries:
            offsets: list[str] = [str(o) for o in sorted(entry.clean_offsets)]
            _w(f"  - cells: [{ci}, {cj}]")
            _w(f"    transpose: {entry.transposition}")
            _w(f"    offsets: {offsets}")
    _w("")


def _emit_summary(*, lines: list[str], tables: CellTables) -> None:
    """Summary scalars closing the YAML document."""
    _w = lines.append
    _w(f"episode_fit_cell_count: {len(tables.episode_fit_cells)}")
    _w(f"best_pair: {list(tables.best_pair)}")
    _w(f"best_pair_clean_count: {tables.best_pair_clean_count}")
