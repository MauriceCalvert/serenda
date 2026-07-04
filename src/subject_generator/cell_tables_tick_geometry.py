"""Tick-grid geometry + cell-pair consonance check for episode cell tables."""

import bisect
import dataclasses
from fractions import Fraction

from subject_generator.cells import (
    COMPLEMENTARITY_MIN_FRACTION,
    Cell,
)
from theory.sg_constants import SLOTS_PER_WHOLE_NOTE

# Tick grid: all Fraction durations become plain ints in the hot path.
_TPW: int = SLOTS_PER_WHOLE_NOTE  # ticks per whole note


# ---------------------------------------------------------------------------
# Tick conversion helpers
# ---------------------------------------------------------------------------


def frac_to_tick(f: Fraction) -> int:
    """Convert a Fraction (in whole-note units) to an integer tick."""
    t: int = int(f * _TPW)
    assert t * Fraction(1, _TPW) == f, (
        f"Duration {f} is not a multiple of 1/{_TPW}"
    )
    return t


def tick_to_frac(t: int) -> Fraction:
    """Convert an integer tick back to a Fraction."""
    return Fraction(t, _TPW)


# ---------------------------------------------------------------------------
# Prepared tick geometry for a cell set
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class TickGeometry:
    """Tick-domain view of a cell set: onsets, ends, degrees, and the metre grid."""
    cell_onsets_t: list[list[int]]
    cell_ends_t: list[int]
    cell_deg_lists: list[list[int]]
    cell_onset_sets: list[frozenset[int]]
    offsets_grid_t: list[int]
    bar_t: int
    strong_set: frozenset[int]


def prepare_tick_geometry(
    cells: list[Cell],
    metre: tuple[int, int],
    bar_length: Fraction,
) -> TickGeometry:
    """Convert a cell set to the integer tick grid used by the hot path."""
    cell_onsets_t: list[list[int]] = []
    cell_ends_t: list[int] = []
    for c in cells:
        ons: list[int] = []
        pos: int = 0
        for dur in c.durations:
            ons.append(pos)
            pos += frac_to_tick(dur)
        cell_onsets_t.append(ons)
        cell_ends_t.append(pos)
    cell_deg_lists: list[list[int]] = [list(c.degrees) for c in cells]

    beat_t: int = frac_to_tick(Fraction(1, metre[1]))
    bar_t: int = frac_to_tick(bar_length)
    half_bar_t: int = bar_t // 2

    # Offset grid in ticks.
    offsets_grid_t: list[int] = list(range(0, bar_t + beat_t, beat_t))

    # Pre-compute complementarity per cell (set of onset ticks).
    cell_onset_sets: list[frozenset[int]] = [
        frozenset(ons) for ons in cell_onsets_t
    ]

    # Strong-beat set within one bar (pre-computed for the metre).
    strong_set: frozenset[int] = frozenset({0, half_bar_t})

    return TickGeometry(
        cell_onsets_t=cell_onsets_t,
        cell_ends_t=cell_ends_t,
        cell_deg_lists=cell_deg_lists,
        cell_onset_sets=cell_onset_sets,
        offsets_grid_t=offsets_grid_t,
        bar_t=bar_t,
        strong_set=strong_set,
    )


# ---------------------------------------------------------------------------
# Cell-pair consonance check (all-integer)
# ---------------------------------------------------------------------------


def _scan_parallel_clean(
    pts: list[int],
    a_ons: list[int],
    a_deg: list[int],
    b_shifted: list[int],
    b_deg: list[int],
    safe_set: frozenset[int],
    bar_t: int,
    strong_set: frozenset[int],
) -> bool:
    """Scan merged onset points for strong-beat and parallel-perfect violations."""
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


def is_cell_clean_ticks(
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
    pts: list[int] = sorted(
        {o for o in a_ons if ov_start <= o < ov_end}
        | {o for o in b_shifted if ov_start <= o < ov_end}
    )
    if not pts:
        return False

    # Complementarity (uses all attacks, not just overlap).
    b_shifted_set: set[int] = set(b_shifted)
    total_attacks: int = len(a_onset_set | b_shifted_set)
    non_coincident: int = total_attacks - len(a_onset_set & b_shifted_set)
    if total_attacks > 0 and non_coincident / total_attacks < COMPLEMENTARITY_MIN_FRACTION:
        return False

    return _scan_parallel_clean(
        pts=pts,
        a_ons=a_ons,
        a_deg=a_deg,
        b_shifted=b_shifted,
        b_deg=b_deg,
        safe_set=safe_set,
        bar_t=bar_t,
        strong_set=strong_set,
    )
