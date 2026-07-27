"""Certify driver (spec T7): run the HARD faithfulness gate over the whole T1..T6 stack and
emit a snapshot report (row counts + SOFT verify-tail diagnostics). Asserts every HARD check
is 0 -- the faithfulness gate is green or it throws with the offending counts. Requires the
full decoration to have been built.

    PYTHONPATH=<worktree> python -m analysis.interpret.certify_build \
        --db gestures/corpus/bach_clean.db
"""
from __future__ import annotations

import argparse
import sqlite3
import sys

from analysis.interpret import certify

_COUNTS = ("tKeyArea", "tHarmony", "tNoteRole", "tCadence", "tSection", "tCell",
           "tCellOccurrence", "tTheme", "tPieceClass")
_SOFT = (
    ("final unknown", "SELECT COUNT(*) FROM tCadence WHERE is_final=1 AND type='unknown'"),
    ("cell spans zero-length", "SELECT COUNT(*) FROM tCellOccurrence WHERE off_hi=off_lo"),
    ("chord@0.0 (no harmony)", "SELECT COUNT(*) FROM tNoteRole WHERE role='chord' AND confidence=0.0"),
    ("nct flagged (R015)", "SELECT COUNT(*) FROM tNoteRole WHERE flagged=1"),
    ("keyarea conf<0.05", "SELECT COUNT(*) FROM tKeyArea WHERE confidence<0.05"),
    ("answer w/o subject", "SELECT COUNT(*) FROM (SELECT piece FROM tTheme WHERE role='answer' "
     "AND piece NOT IN (SELECT piece FROM tTheme WHERE role='subject'))"),
    ("class conf<0.6", "SELECT COUNT(*) FROM tPieceClass WHERE confidence<0.6"),
)


def run_certify(db_path: str) -> str:
    """Run every HARD check + render the report; assert the gate is green. Returns report."""
    conn = sqlite3.connect(db_path, timeout=60)
    hard = {name: fn(conn) for name, fn in certify.HARD}
    report = _render(conn, hard)
    conn.close()
    failed = {k: v for k, v in hard.items() if v > 0}
    assert not failed, f"T7 faithfulness gate RED: {failed}\n{report}"
    return report


def _render(conn: sqlite3.Connection, hard: dict) -> str:
    lines = ["bach_clean decoration -- T7 certify", "=" * 40, "HARD gate (each must be 0):"]
    lines += [f"  {name:22s} {v}" for name, v in hard.items()]
    lines += ["", "row counts:"]
    lines += [f"  {t:22s} {conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]}"
              for t in _COUNTS]
    lines += ["", "SOFT diagnostics (verify tail, not fatal):"]
    lines += [f"  {label:26s} {conn.execute(sql).fetchone()[0]}" for label, sql in _SOFT]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 T7 faithfulness certify for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    args = ap.parse_args()
    sys.stdout.write(run_certify(args.db) + "\n")


if __name__ == "__main__":
    main()
