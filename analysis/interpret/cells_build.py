"""Vocabulary driver (spec T5): mine interval cells from Tier-1 ``tNoteDeco.mel_interval``
per (piece, voice), aggregate document frequency across the corpus, and write ``tCell``
(with idf + distinctiveness label) + ``tCellOccurrence``. Requires the decorator to have
run. Dated snapshot (run_date).

    PYTHONPATH=<worktree> python -m analysis.interpret.cells_build \
        --db gestures/corpus/bach_clean.db --run-date 2026-07-23
"""
from __future__ import annotations

import argparse
import sqlite3
import sys

from analysis.decoration.rows import piece_ids
from analysis.interpret import cells, cells_schema

_METHOD = "interval-ngram"


def build_cells(db_path: str, run_date: str) -> dict[str, int]:
    """Populate ``tCell`` + ``tCellOccurrence``; return counts."""
    conn = sqlite3.connect(db_path, timeout=60)
    assert _has_table(conn, "tNoteDeco"), "tNoteDeco missing -- run the decorator first"
    cells_schema.rebuild_cells(conn)
    pids = [pid for pid in piece_ids(conn) if _has_notes(conn, pid)]
    n_pieces = len(pids)
    agg = _aggregate(conn, pids)
    cell_id = _insert_cells(conn, agg, n_pieces, run_date)
    n_occ = _insert_occurrences(conn, pids, cell_id, run_date)
    conn.commit()
    conn.close()
    return {"pieces": n_pieces, "cells": len(agg), "occurrences": n_occ}


def _aggregate(conn: sqlite3.Connection, pids: list[int]) -> dict[tuple, tuple[int, int]]:
    acc: dict[tuple, list] = {}
    for pid in pids:
        for _voice, ivs, offs in _voice_streams(conn, pid):
            for oc in cells.cells(ivs, offs):
                a = acc.setdefault(oc.intervals, [0, set()])
                a[0] += 1
                a[1].add(pid)
    return {tup: (tf, len(pieces)) for tup, (tf, pieces) in acc.items()}


def _insert_cells(conn: sqlite3.Connection, agg: dict, n_pieces: int,
                  run_date: str) -> dict[tuple, int]:
    cell_id: dict[tuple, int] = {}
    for tup, (tf, df) in agg.items():
        cell_id[tup] = conn.execute(
            "INSERT INTO tCell (n, intervals, df, tf, idf, label, method, run_date) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (len(tup), ",".join(map(str, tup)), df, tf, cells.idf(df, n_pieces),
             cells.label(df, n_pieces), _METHOD, run_date)).lastrowid
    return cell_id


def _insert_occurrences(conn: sqlite3.Connection, pids: list[int], cell_id: dict,
                        run_date: str) -> int:
    total = 0
    for pid in pids:
        rows = [(cell_id[oc.intervals], pid, voice, oc.off_lo, oc.off_hi, _METHOD, run_date)
                for voice, ivs, offs in _voice_streams(conn, pid)
                for oc in cells.cells(ivs, offs)]
        conn.executemany("INSERT INTO tCellOccurrence (cell, piece, voice, off_lo, off_hi, "
                         "method, run_date) VALUES (?,?,?,?,?,?,?)", rows)
        total += len(rows)
    return total


def _voice_streams(conn: sqlite3.Connection, pid: int) -> list[tuple]:
    streams: dict[str | None, tuple[list, list]] = {}
    for voice, mel, off in conn.execute(
            "SELECT n.voice, d.mel_interval, n.Offset FROM tNote n JOIN tTrack t ON "
            "n.track = t.ID JOIN tNoteDeco d ON d.note_id = n.ID WHERE t.piece = ? "
            "ORDER BY n.voice, n.Offset, n.midiNote", (pid,)):   # match line.py so the
                                                                 # interval stream + stored
                                                                 # offsets share one axis
        acc = streams.setdefault(voice, ([], []))
        acc[0].append(mel)
        acc[1].append(float(off))
    return [(v, ivs, offs) for v, (ivs, offs) in streams.items()]


def _has_notes(conn: sqlite3.Connection, pid: int) -> bool:
    return conn.execute("SELECT 1 FROM tNoteDeco WHERE piece = ? LIMIT 1", (pid,)).fetchone() \
        is not None


def _has_table(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND "
                        "name = ?", (name,)).fetchone() is not None


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 mined-cell vocabulary for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"cells: {build_cells(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
