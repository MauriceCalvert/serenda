"""Vertical/horizontal pair tables + derived summary for episode cell tables."""

import dataclasses
import logging

from common.domain import CompatEntry
from subject_generator.cells import (
    BOUNDARY_SMOOTHNESS_MIN,
    Cell,
)
from subject_generator.cell_tables_tick_geometry import (
    TickGeometry,
    is_cell_clean_ticks,
    tick_to_frac,
)
from theory.harmony import (
    degree_distance,
    wrap_degree,
)

_logger: logging.Logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Vertical table (unordered cell pairs, all transpositions)
# ---------------------------------------------------------------------------


def _pair_entries(
    geom: TickGeometry,
    a_ons: list[int],
    a_deg: list[int],
    a_end: int,
    a_onset_set: frozenset[int],
    b_ons: list[int],
    b_end_raw: int,
    b_onset_set: frozenset[int],
    j: int,
    valid_offsets: list[int],
    safe_set: frozenset[int],
) -> list[CompatEntry]:
    """Clean-offset entries for one cell pair across all transpositions."""
    pair_entries: list[CompatEntry] = []
    for t in range(-5, 6):
        b_degrees: list[int] = [wrap_degree(d=d + t) for d in geom.cell_deg_lists[j]]
        clean_offsets_t: list[int] = []
        for ofs_t in valid_offsets:
            if is_cell_clean_ticks(
                a_ons=a_ons,
                a_deg=a_deg,
                a_end=a_end,
                a_onset_set=a_onset_set,
                b_ons=b_ons,
                b_deg=b_degrees,
                b_end_raw=b_end_raw,
                b_onset_set=b_onset_set,
                ofs=ofs_t,
                safe_set=safe_set,
                bar_t=geom.bar_t,
                strong_set=geom.strong_set,
            ):
                clean_offsets_t.append(ofs_t)
        if clean_offsets_t:
            pair_entries.append(CompatEntry(
                transposition=t,
                clean_offsets=frozenset(
                    tick_to_frac(ot) for ot in clean_offsets_t
                ),
            ))
    return pair_entries


def build_vertical_table(
    cells: list[Cell],
    geom: TickGeometry,
    safe_set: frozenset[int],
) -> dict[tuple[int, int], list[CompatEntry]]:
    """Build the vertical compatibility table for all cell pairs."""
    n: int = len(cells)
    vertical: dict[tuple[int, int], list[CompatEntry]] = {}
    for i in range(n):
        a_ons: list[int] = geom.cell_onsets_t[i]
        a_deg: list[int] = geom.cell_deg_lists[i]
        a_end: int = geom.cell_ends_t[i]
        a_onset_set: frozenset[int] = geom.cell_onset_sets[i]
        for j in range(i + 1, n):
            b_ons: list[int] = geom.cell_onsets_t[j]
            b_end_raw: int = geom.cell_ends_t[j]
            b_onset_set: frozenset[int] = geom.cell_onset_sets[j]
            # Pre-filter: which offsets produce overlap?
            valid_offsets: list[int] = [
                ofs for ofs in geom.offsets_grid_t
                if max(0, ofs) < min(a_end, b_end_raw + ofs)
            ]
            if not valid_offsets:
                continue
            pair_entries: list[CompatEntry] = _pair_entries(
                geom=geom,
                a_ons=a_ons,
                a_deg=a_deg,
                a_end=a_end,
                a_onset_set=a_onset_set,
                b_ons=b_ons,
                b_end_raw=b_end_raw,
                b_onset_set=b_onset_set,
                j=j,
                valid_offsets=valid_offsets,
                safe_set=safe_set,
            )
            if pair_entries:
                vertical[(i, j)] = pair_entries
    return vertical


# ---------------------------------------------------------------------------
# Horizontal table (ordered pairs, both directions)
# ---------------------------------------------------------------------------


def build_horizontal_table(cells: list[Cell]) -> dict[tuple[int, int], float]:
    """Build the horizontal chaining table for ordered cell pairs."""
    n: int = len(cells)
    horizontal: dict[tuple[int, int], float] = {}
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            dist: int = abs(degree_distance(
                d1=cells[i].degrees[-1],
                d2=cells[j].degrees[0],
            ))
            smoothness: float = max(0.0, 1.0 - dist / 3.0)
            if smoothness >= BOUNDARY_SMOOTHNESS_MIN:
                horizontal[(i, j)] = smoothness
    return horizontal


# ---------------------------------------------------------------------------
# Derived summary from the vertical table
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class VerticalSummary:
    """Derived fields distilled from the vertical table."""
    fit_cells: set[int]
    best_pair: tuple[int, int]
    best_count: int


def summarise_vertical(
    vertical: dict[tuple[int, int], list[CompatEntry]],
    horizontal: dict[tuple[int, int], float],
    n: int,
) -> VerticalSummary:
    """Distil fit cells, the best pair, and clean totals; log the summary."""
    fit_cells: set[int] = {idx for pair in vertical for idx in pair}

    best_pair: tuple[int, int] = (0, 1) if n >= 2 else (0, 0)
    best_count: int = 0
    total_clean: int = 0
    for (ci, cj), elist in vertical.items():
        pair_total: int = sum(len(e.clean_offsets) for e in elist)
        total_clean += pair_total
        if pair_total > best_count:
            best_count = pair_total
            best_pair = (ci, cj)
    _logger.info(
        "Cell tables: %d cells, %d vertical pairs, %d horizontal chains, %d total clean",
        n, len(vertical), len(horizontal), total_clean,
    )
    _logger.info(
        "  fit cells: %d/%d, best pair: %s (clean=%d)",
        len(fit_cells), n, best_pair, best_count,
    )

    return VerticalSummary(
        fit_cells=fit_cells,
        best_pair=best_pair,
        best_count=best_count,
    )
