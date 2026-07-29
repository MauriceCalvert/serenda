"""Tier-2 spine driver (spec T1): detect key areas over the clean corpus and write
``tKeyArea`` with the home key anchored to the catalogue (operator ruling 2026-07-22).

A named piece takes its home key from the catalogue (``keypitch``/``keymode``) and the
detector supplies the modulation map away and back; an unnamed/flagged piece falls
back to the detected home. Every row is stamped with ``run_date`` -- a dated snapshot
(E008), not byte-determinism.

    PYTHONPATH=<worktree> python -m analysis.interpret.interpret_build \
        --db gestures/corpus/bach_clean.db --run-date 2026-07-22
"""
from __future__ import annotations

import argparse
import sqlite3
import sys

from analysis.decoration.rows import load_piece_notes, piece_ids
from analysis.interpret import keyarea_schema
from analysis.interpret.keyarea import KeyArea, anchor_home, key_areas
from analysis.interpret.keyprofiles import catalogue_tonic

_KNOWN = frozenset({"C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#",
                    "Ab", "A", "A#", "Bb", "B"})


def build_keyareas(db_path: str, run_date: str) -> dict[str, int]:
    """Populate ``tKeyArea`` for every piece; return {'pieces','areas','anchored'}."""
    conn = sqlite3.connect(db_path, timeout=60)
    keyarea_schema.rebuild_keyarea(conn)
    report = {"pieces": 0, "areas": 0, "anchored": 0}
    for pid in piece_ids(conn):
        notes = load_piece_notes(conn, pid)
        if not notes:
            continue
        areas = _areas_for(conn, pid, notes)
        conn.executemany(
            "INSERT INTO tKeyArea (piece, bar_lo, bar_hi, key, mode, method, confidence, "
            "run_date) VALUES (?,?,?,?,?,?,?,?)",
            [(pid, a.bar_lo, a.bar_hi, a.key, a.mode, a.method, a.confidence, run_date)
             for a in areas])
        report["pieces"] += 1
        report["areas"] += len(areas)
        report["anchored"] += sum(1 for a in areas if a.method == "anchored")
    conn.commit()
    conn.close()
    return report


def _areas_for(conn: sqlite3.Connection, pid: int, notes: list) -> list[KeyArea]:
    detected = key_areas(notes)
    meta = dict(conn.execute("SELECT type, value FROM tMeta WHERE piece = ? AND "
                             "type IN ('keypitch','keymode')", (pid,)).fetchall())
    kp, km = meta.get("keypitch"), meta.get("keymode")
    if kp in _KNOWN and km in ("major", "minor"):
        ct, cm = catalogue_tonic(kp, km)
        return anchor_home(detected, ct, cm, f"{kp} {km}")
    return detected


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 key-area spine for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True, help="ISO date stamp for the snapshot")
    args = ap.parse_args()
    report = build_keyareas(args.db, args.run_date)
    sys.stdout.write(f"key-areas: {report}\n")


if __name__ == "__main__":
    main()
