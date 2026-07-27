"""Per-piece timing provenance -- mark the sources that were PLAYED IN rather than
sequenced from score (requantisation spec S3, S7 step 2). Part of Phase 6 (hygiene).

The corpus is crowd-sourced, so exactness is a per-contributor property. A note is exact
when both its ``rawOffset`` and ``rawDuration`` land on a rational grid; the scan escalates
coarse -> fine (spec D2) and accepts only an exact fit. Whole-piece granularity (spec D3):
one off-grid note makes the whole piece unreliable, because a partly-requantised piece
would push mixed-state handling onto every downstream consumer.

Writes two ``tMeta`` rows and no note data:
  ``timing_exactness``   -- every piece: the fraction of notes that fit, so a later
                            re-threshold needs no re-scan.
  ``timing_unreliable``  -- flagged pieces only, value ``off_grid``.
Flag, never delete (spec D4), mirroring ``bar_unreliable`` in ``midi_populate``.
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean.constants import TIMING_EPS, TIMING_GRID_COARSE, TIMING_GRID_FINE

_GRIDS = (TIMING_GRID_COARSE, TIMING_GRID_FINE)
_REASON = "off_grid"
_META_TYPES = ("timing_exactness", "timing_unreliable")


def note_grid(raw_offset: float, raw_duration: float) -> int | None:
    """The coarsest grid BOTH raw values land on exactly, else ``None``.

    Pure. ``None`` is the honest answer for a value on no small rational grid -- it is what
    marks a piece unquantisable, so it must never be softened into a nearest-fit.
    """
    for grid in _GRIDS:
        if _exact_on(raw_offset, grid) and _exact_on(raw_duration, grid):
            return grid
    return None


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Scan every piece; write the exactness meta + the unreliable flag. Returns counts."""
    conn.executemany("DELETE FROM tMeta WHERE type = ?", [(t,) for t in _META_TYPES])
    report = {"timing_scanned": 0, "timing_coarse_exact": 0, "timing_fine_rescued": 0,
              "timing_unreliable": 0}
    for (pid,) in conn.execute("SELECT ID FROM tPiece").fetchall():
        _scan_piece(conn, pid, report)
    conn.commit()
    return report


def _scan_piece(conn: sqlite3.Connection, pid: int, report: dict[str, int]) -> None:
    rows = conn.execute("SELECT n.rawOffset, n.rawDuration FROM tNote n JOIN tTrack t ON "
                        "n.track = t.ID WHERE t.piece = ?", (pid,)).fetchall()
    if not rows:
        return
    assert all(o is not None and d is not None for o, d in rows), (
        f"piece {pid}: tNote.rawOffset/rawDuration hold NULLs -- the raw columns are the "
        "only surviving record of the source timing, so a NULL is an extractor defect to "
        "fix at source, not to skip here")
    grids = [note_grid(float(o), float(d)) for o, d in rows]
    fitted = [g for g in grids if g is not None]
    report["timing_scanned"] += 1
    _write_meta(conn, pid, "timing_exactness", f"{len(fitted) / len(rows):.6f}")
    if len(fitted) < len(rows):
        _write_meta(conn, pid, "timing_unreliable", _REASON)
        report["timing_unreliable"] += 1
        return
    key = "timing_coarse_exact" if set(fitted) == {TIMING_GRID_COARSE} else "timing_fine_rescued"
    report[key] += 1


def _exact_on(value: float, grid: int) -> bool:
    """True when ``value`` lands on a 1/``grid`` lattice point."""
    scaled = value * grid
    return abs(scaled - round(scaled)) < TIMING_EPS


def _write_meta(conn: sqlite3.Connection, pid: int, typ: str, value: str) -> None:
    conn.execute("INSERT INTO tMeta (piece, type, value) VALUES (?, ?, ?)", (pid, typ, value))
