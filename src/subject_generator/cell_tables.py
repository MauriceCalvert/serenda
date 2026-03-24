"""Cell table building: vertical compatibility + horizontal chaining for episode cells."""

import bisect
import logging
from fractions import Fraction

from src.domain import CellTables, CompatEntry
from src.subject_generator.cells import (
    BOUNDARY_SMOOTHNESS_MIN,
    COMPLEMENTARITY_MIN_FRACTION,
    Cell,
)
from src.subject_generator.constants import (
    CELL_TABLE_MAX_CELLS,
    SLOTS_PER_WHOLE_NOTE,
)
from src.subject_generator.harmony import (
    degree_distance,
    wrap_degree,
)


_logger: logging.Logger = logging.getLogger(__name__)

# Tick grid: all Fraction durations become plain ints in the hot path.
_TPW: int = SLOTS_PER_WHOLE_NOTE  # ticks per whole note


# ---------------------------------------------------------------------------
# Tick conversion helpers
# ---------------------------------------------------------------------------


def _frac_to_tick(f: Fraction) -> int:
    """Convert a Fraction (in whole-note units) to an integer tick."""
    t: int = int(f * _TPW)
    assert t * Fraction(1, _TPW) == f, (
        f"Duration {f} is not a multiple of 1/{_TPW}"
    )
    return t


def _tick_to_frac(t: int) -> Fraction:
    """Convert an integer tick back to a Fraction."""
    return Fraction(t, _TPW)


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
    from src.subject_generator.harmony import combined_safe_intervals
    safe_set: frozenset[int] = combined_safe_intervals(distances=inversion_distances)

    # Cap cell count for O(n^2) scalability.
    if len(cells) > CELL_TABLE_MAX_CELLS:
        cells = _select_diverse_cells(cells=cells, cap=CELL_TABLE_MAX_CELLS)
    n: int = len(cells)

    # --- Convert to tick grid at the boundary ---
    cell_onsets_t: list[list[int]] = []
    cell_ends_t: list[int] = []
    for c in cells:
        ons: list[int] = []
        pos: int = 0
        for dur in c.durations:
            ons.append(pos)
            pos += _frac_to_tick(dur)
        cell_onsets_t.append(ons)
        cell_ends_t.append(pos)
    cell_deg_lists: list[list[int]] = [list(c.degrees) for c in cells]

    beat_t: int = _frac_to_tick(Fraction(1, metre[1]))
    bar_t: int = _frac_to_tick(bar_length)
    half_bar_t: int = bar_t // 2

    # Offset grid in ticks.
    offsets_grid_t: list[int] = list(range(0, bar_t + beat_t, beat_t))

    # Pre-compute complementarity per cell (set of onset ticks).
    cell_onset_sets: list[frozenset[int]] = [
        frozenset(ons) for ons in cell_onsets_t
    ]

    # Strong-beat set within one bar (pre-computed for the metre).
    strong_set: frozenset[int] = frozenset({0, half_bar_t})

    # Vertical table
    vertical: dict[tuple[int, int], list[CompatEntry]] = {}
    for i in range(n):
        a_ons: list[int] = cell_onsets_t[i]
        a_deg: list[int] = cell_deg_lists[i]
        a_end: int = cell_ends_t[i]
        a_onset_set: frozenset[int] = cell_onset_sets[i]
        for j in range(i + 1, n):
            b_ons: list[int] = cell_onsets_t[j]
            b_end_raw: int = cell_ends_t[j]
            b_onset_set: frozenset[int] = cell_onset_sets[j]
            # Pre-filter: which offsets produce overlap?
            valid_offsets: list[int] = [
                ofs for ofs in offsets_grid_t
                if max(0, ofs) < min(a_end, b_end_raw + ofs)
            ]
            if not valid_offsets:
                continue
            pair_entries: list[CompatEntry] = []
            for t in range(-5, 6):
                b_degrees: list[int] = [wrap_degree(d=d + t) for d in cell_deg_lists[j]]
                clean_offsets_t: list[int] = []
                for ofs_t in valid_offsets:
                    if _is_cell_clean_ticks(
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
                        bar_t=bar_t,
                        strong_set=strong_set,
                    ):
                        clean_offsets_t.append(ofs_t)
                if clean_offsets_t:
                    pair_entries.append(CompatEntry(
                        transposition=t,
                        clean_offsets=frozenset(
                            _tick_to_frac(ot) for ot in clean_offsets_t
                        ),
                    ))
            if pair_entries:
                vertical[(i, j)] = pair_entries

    # Horizontal table (ordered pairs, both directions)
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

    # Derived fields from vertical
    fit_cells: set[int] = set()
    for (ci, cj) in vertical:
        fit_cells.add(ci)
        fit_cells.add(cj)

    best_pair: tuple[int, int] = (0, 1) if n >= 2 else (0, 0)
    best_count: int = 0
    for (ci, cj), elist in vertical.items():
        total: int = sum(len(e.clean_offsets) for e in elist)
        if total > best_count:
            best_count = total
            best_pair = (ci, cj)

    # Log
    total_clean: int = sum(
        sum(len(e.clean_offsets) for e in elist)
        for elist in vertical.values()
    )
    _logger.info(
        "Cell tables: %d cells, %d vertical pairs, %d horizontal chains, %d total clean",
        n, len(vertical), len(horizontal), total_clean,
    )
    _logger.info(
        "  fit cells: %d/%d, best pair: %s (clean=%d)",
        len(fit_cells), n, best_pair, best_count,
    )

    return CellTables(
        cells=tuple(cells),
        vertical=vertical,
        horizontal=horizontal,
        episode_fit_cells=frozenset(fit_cells),
        best_pair=best_pair,
        best_pair_clean_count=best_count,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------


def _select_diverse_cells(
    cells: list[Cell],
    cap: int,
) -> list[Cell]:
    """Select a diverse subset of cells, preserving source and duration variety."""
    by_source: dict[str, list[Cell]] = {}
    for c in cells:
        by_source.setdefault(c.source, []).append(c)
    for src in by_source:
        seen_durs: set[tuple[Fraction, ...]] = set()
        unique: list[Cell] = []
        rest: list[Cell] = []
        for c in by_source[src]:
            if c.durations not in seen_durs:
                seen_durs.add(c.durations)
                unique.append(c)
            else:
                rest.append(c)
        by_source[src] = unique + rest
    selected: list[Cell] = []
    sources: list[str] = sorted(by_source.keys())
    idx: dict[str, int] = {s: 0 for s in sources}
    while len(selected) < cap:
        added: bool = False
        for src in sources:
            if idx[src] < len(by_source[src]) and len(selected) < cap:
                selected.append(by_source[src][idx[src]])
                idx[src] += 1
                added = True
        if not added:
            break
    return selected


def _is_cell_clean_ticks(
    a_ons: list[int],
    a_deg: list[int],
    a_end: int,
    a_onset_set: frozenset[int],
    b_ons: list[int],
    b_deg: list[int],
    b_end_raw: int,
    b_onset_set: frozenset[int],
    ofs: int,
    safe_set: frozenset[int],
    bar_t: int,
    strong_set: frozenset[int],
) -> bool:
    """All-integer version of the cell-pair consonance check."""
    b_shifted: list[int] = [o + ofs for o in b_ons]
    b_end: int = b_end_raw + ofs

    ov_start: int = max(0, ofs)
    ov_end: int = min(a_end, b_end)
    if ov_start >= ov_end:
        return False

    # Merge onset points in overlap region.
    pts: list[int] = sorted(set(
        [o for o in a_ons if ov_start <= o < ov_end] +
        [o for o in b_shifted if ov_start <= o < ov_end]
    ))
    if not pts:
        return False

    # Complementarity (uses all attacks, not just overlap).
    b_shifted_set: frozenset[int] = frozenset(b_shifted)
    total_attacks: int = len(a_onset_set | b_shifted_set)
    non_coincident: int = total_attacks - len(a_onset_set & b_shifted_set)
    if total_attacks > 0 and non_coincident / total_attacks < COMPLEMENTARITY_MIN_FRACTION:
        return False

    prev_iv: int = -1
    prev_da: int = 0
    prev_db: int = 0

    for pt in pts:
        # Inline bisect_right for degree lookup.
        idx_a: int = bisect.bisect_right(a_ons, pt) - 1
        da: int = a_deg[max(idx_a, 0)]
        idx_b: int = bisect.bisect_right(b_shifted, pt) - 1
        db: int = b_deg[max(idx_b, 0)]
        iv: int = (da - db) % 7

        # Strong-beat check: position mod bar in the strong set.
        if pt % bar_t in strong_set:
            if iv not in safe_set:
                return False

        # Parallel perfect interval check.
        if prev_iv == iv and iv in (0, 4):
            dir_a: int = da - prev_da
            dir_b: int = db - prev_db
            if dir_a != 0 and dir_b != 0 and (dir_a > 0) == (dir_b > 0):
                return False
        prev_iv = iv
        prev_da = da
        prev_db = db

    return True
