"""Harmonic-grid driver (spec T2). Consumes Tier-1 ``tSlice`` and Tier-2 ``tKeyArea``,
segments each piece's slices into chord spans, and labels each with its local key +
function. Requires the decorator (tSlice) and the key-area build (tKeyArea) to have run
first. Dated snapshot (run_date).

    PYTHONPATH=<worktree> python -m analysis.interpret.harmony_build \
        --db gestures/corpus/bach_clean.db --run-date 2026-07-22
"""
from __future__ import annotations

import argparse
import bisect
import sqlite3
import sys

from analysis.decoration.music import name_to_pc
from analysis.decoration.rows import piece_ids
from analysis.interpret import harmony, harmony_schema

_METHOD = "template+keyarea"


def build_harmony(db_path: str, run_date: str) -> dict[str, int]:
    """Populate ``tHarmony`` for every piece; return {'pieces','spans'}."""
    conn = sqlite3.connect(db_path, timeout=60)
    assert _has_table(conn, "tSlice"), "tSlice missing -- run the Tier-1 decorator first"
    assert _has_table(conn, "tKeyArea"), "tKeyArea missing -- run interpret.interpret_build first"
    harmony_schema.rebuild_harmony(conn)
    report = {"pieces": 0, "spans": 0}
    for pid in piece_ids(conn):
        spans = _harmonise(conn, pid, run_date)
        if spans:
            report["pieces"] += 1
            report["spans"] += spans
    conn.commit()
    conn.close()
    return report


def _harmonise(conn: sqlite3.Connection, pid: int, run_date: str) -> int:
    slices = [(float(o), frozenset(int(x) for x in ps.split(",") if x != ""), int(b))
              for o, ps, b in conn.execute(
                  "SELECT offset, pitchset, bass_pc FROM tSlice WHERE piece = ? ORDER BY offset",
                  (pid,))]
    if not slices:
        return 0
    bar_offsets, bars = _bar_map(conn, pid)
    areas = conn.execute("SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE piece = ? "
                         "ORDER BY bar_lo", (pid,)).fetchall()
    rows = []
    for cs in harmony.segment(slices):
        bar = _bar_at(cs.onset, bar_offsets, bars)
        area = _area_at(bar, areas)
        if area is None:
            continue
        key, mode = area[2], area[3]
        tonic = name_to_pc(key.split()[0])
        func = harmony.function(cs.root_pc, cs.quality, tonic, mode)
        rows.append((pid, cs.onset, cs.span, key, cs.root_pc, cs.quality,
                     harmony.inversion(cs.root_pc, cs.bass_pc), cs.bass_pc, func,
                     _METHOD, cs.confidence, run_date))
    conn.executemany(
        "INSERT INTO tHarmony (piece, onset, span, local_key, root_pc, quality, inversion, "
        "bass_pc, function, method, confidence, run_date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    return len(rows)


def _bar_map(conn: sqlite3.Connection, pid: int) -> tuple[list[float], list[int]]:
    pairs = sorted(set(conn.execute(
        "SELECT n.Offset, n.bar FROM tNote n JOIN tTrack t ON n.track = t.ID WHERE t.piece = ?",
        (pid,)).fetchall()))
    return [float(o) for o, _ in pairs], [int(b) for _, b in pairs]


def _bar_at(onset: float, offsets: list[float], bars: list[int]) -> int:
    if not offsets:
        return 1
    i = bisect.bisect_right(offsets, onset + 1e-9) - 1
    return bars[max(i, 0)]


def _area_at(bar: int, areas: list) -> tuple | None:
    for lo, hi, key, mode in areas:
        if lo <= bar <= hi:
            return (lo, hi, key, mode)
    return areas[-1] if areas else None


def _has_table(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND name = ?",
                        (name,)).fetchone() is not None


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 harmonic grid for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"harmony: {build_harmony(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
