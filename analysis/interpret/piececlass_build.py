"""Classification driver (spec T6): read the Tier-1..T5 feature record per piece, apply the
authored form-type / idiom / texture heuristics, and write ``tPieceClass`` (per-axis + a min
overall confidence). Requires the decorator + T4 cadences/sections + T5 theme + figures.
Dated snapshot (run_date).

    PYTHONPATH=<worktree> python -m analysis.interpret.piececlass_build \
        --db gestures/corpus/bach_clean.db --run-date 2026-07-23
"""
from __future__ import annotations

import argparse
import sqlite3
import sys

from analysis.decoration.rows import piece_ids
from analysis.interpret import piececlass, piececlass_schema
from analysis.interpret.piececlass_features import features

_METHOD = "authored-heuristic"


def build_piececlass(db_path: str, run_date: str) -> dict[str, int]:
    """Populate ``tPieceClass`` for every piece; return counts."""
    conn = sqlite3.connect(db_path, timeout=60)
    for tbl in ("tTheme", "tFigureShape", "tCadence", "tSection", "tPieceMetric"):
        assert _has_table(conn, tbl), f"{tbl} missing -- run its build first"
    piececlass_schema.rebuild_piececlass(conn)
    report = {"pieces": 0, "verify_tail": 0}
    rows = []
    for pid in piece_ids(conn):
        row = _classify(conn, pid, run_date)
        if row is not None:
            rows.append(row)
            report["pieces"] += 1
            report["verify_tail"] += int(row[7] < 0.6)     # row[7] = overall confidence
    conn.executemany(
        "INSERT INTO tPieceClass (piece, form_type, form_conf, idiom, idiom_conf, texture, "
        "texture_conf, confidence, method, run_date) VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
    conn.commit()
    conn.close()
    return report


def _classify(conn: sqlite3.Connection, pid: int, run_date: str) -> tuple | None:
    if not conn.execute("SELECT 1 FROM tNote n JOIN tTrack t ON n.track = t.ID "
                        "WHERE t.piece = ? LIMIT 1", (pid,)).fetchone():
        return None
    f = features(conn, pid)
    form, fc = piececlass.classify_form(f)
    idiom, ic = piececlass.classify_idiom(f.arp, f.scale, f.walk, f.leap, f.dur_dom, f.n_fig)
    texture, tc = piececlass.classify_texture(f)
    # overall = mean of the three axis confidences (a summary); the per-axis form_conf /
    # idiom_conf / texture_conf are the actionable signal a consumer thresholds per axis.
    return (pid, form, fc, idiom, ic, texture, tc, round((fc + ic + tc) / 3, 3), _METHOD, run_date)


def _has_table(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND "
                        "name = ?", (name,)).fetchone() is not None


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 piece classification for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"piececlass: {build_piececlass(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
