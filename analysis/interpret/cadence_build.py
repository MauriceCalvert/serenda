"""Cadence + section driver (spec T4). Consumes Tier-1 ``tNoteDeco`` (home-key degree +
beat strength), T3 ``tNoteRole`` (local-key degree) and Tier-2 ``tKeyArea``; detects the
final cadence (home key, last-bar tonic anchor) + interior cadences (local key, at a
rhythmic arrest), and a coarse exordium/body/conclusion map. Dated snapshot (run_date).

    PYTHONPATH=<worktree> python -m analysis.interpret.cadence_build \
        --db gestures/corpus/bach_clean.db --run-date 2026-07-23
"""
from __future__ import annotations

import argparse
import sqlite3
import sys

from analysis.decoration.rows import piece_ids
from analysis.interpret import cadence, cadence_scan, cadence_schema, section

_METHOD = "degree-arrival"
_KNOWN = frozenset({"C", "C#", "Db", "D", "D#", "Eb", "E", "F", "F#", "Gb", "G", "G#",
                    "Ab", "A", "A#", "Bb", "B"})


def build_cadences(db_path: str, run_date: str) -> dict[str, int]:
    """Populate ``tCadence`` + ``tSection`` for every piece; return counts."""
    conn = sqlite3.connect(db_path, timeout=60)
    for tbl in ("tNoteDeco", "tNoteRole", "tKeyArea"):
        assert _has_table(conn, tbl), f"{tbl} missing -- run its build first"
    cadence_schema.rebuild_cadence(conn)
    report = {"pieces": 0, "cadences": 0, "final_unknown": 0, "sections": 0}
    for pid in piece_ids(conn):
        _piece(conn, pid, run_date, report)
    conn.commit()
    conn.close()
    return report


def _piece(conn: sqlite3.Connection, pid: int, run_date: str, report: dict) -> None:
    notes = _load_notes(conn, pid)
    if not notes:
        return
    areas = _areas(conn, pid)
    mode, home_key = _home(conn, pid, areas)
    rows, unknown = _cadence_rows(notes, mode, home_key, areas, pid, run_date)
    conn.executemany("INSERT INTO tCadence (piece, bar, onset, type, strength, is_final, "
                     "key, method, confidence, run_date) VALUES (?,?,?,?,?,?,?,?,?,?)", rows)
    max_bar = max(n.bar for n in notes)
    secs = [(pid, s.phase, s.bar_lo, s.bar_hi, s.kind, _METHOD, s.confidence, run_date)
            for s in section.sections([(a[0], a[1], a[2]) for a in areas], max_bar)]
    conn.executemany("INSERT INTO tSection (piece, phase, bar_lo, bar_hi, kind, method, "
                     "confidence, run_date) VALUES (?,?,?,?,?,?,?,?)", secs)
    report["pieces"] += 1
    report["cadences"] += len(rows)
    report["final_unknown"] += unknown
    report["sections"] += len(secs)


def _cadence_rows(notes: list, mode: str, home_key: str, areas: list, pid: int,
                  run_date: str) -> tuple[list, int]:
    bass = cadence_scan.bass_voice(notes)
    med = cadence_scan.median_duration(notes)
    fa = cadence_scan.final_arrival(notes, bass)
    if fa is None:
        return [], 0
    ct = cadence.classify(fa.approach_deg, fa.arrival_deg, fa.soprano_deg, mode)
    rows = [_row(pid, cadence.make(fa.bar, fa.onset, ct, True), home_key, run_date)]
    for ia in cadence_scan.interior_arrivals(notes, bass, med, fa.onset):
        ict = cadence.classify(ia.approach_deg, ia.arrival_deg, ia.soprano_deg, mode)
        if ict != cadence.UNKNOWN:
            rows.append(_row(pid, cadence.make(ia.bar, ia.onset, ict, False),
                             _area_key(ia.bar, areas, home_key), run_date))
    return rows, int(ct == cadence.UNKNOWN)


def _row(pid: int, cad: cadence.Cadence, key: str, run_date: str) -> tuple:
    return (pid, cad.bar, cad.onset, cad.ctype, cad.strength, int(cad.is_final),
            key, _METHOD, cad.confidence, run_date)


def _load_notes(conn: sqlite3.Connection, pid: int) -> list:
    rows = conn.execute(
        "SELECT n.voice, n.midiNote, n.Offset, n.Duration, n.bar, d.degree, "
        "d.beat_strength, r.local_degree FROM tNote n JOIN tTrack t ON n.track = t.ID "
        "LEFT JOIN tNoteDeco d ON d.note_id = n.ID "
        "LEFT JOIN tNoteRole r ON r.note_id = n.ID "
        # (Offset, midiNote) matches line.py:44 and the 3f7fed9 treatment of cells_build /
        # theme_build. cadence_scan indexes the bass stream POSITIONALLY (bnotes[i-1] is the
        # approach note) while every value stored here is the quantised Offset -- so ordering
        # on rawOffset would pick the approach off a different axis than it compares on.
        # Whole-piece, NOT partitioned by voice: cadence_scan filters to the bass itself, and
        # _top_deg needs every voice sounding at an offset.
        "WHERE t.piece = ? ORDER BY n.Offset, n.midiNote", (pid,)).fetchall()
    return [cadence_scan.Note(v, int(m), float(o), float(du), int(b), hd,
            ld, float(bs) if bs is not None else 0.0) for v, m, o, du, b, hd, bs, ld in rows]


def _areas(conn: sqlite3.Connection, pid: int) -> list[tuple[int, int, str]]:
    return [(int(lo), int(hi), key) for lo, hi, key in conn.execute(
        "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE piece = ? ORDER BY bar_lo", (pid,))]


def _home(conn: sqlite3.Connection, pid: int, areas: list) -> tuple[str, str]:
    meta = dict(conn.execute("SELECT type, value FROM tMeta WHERE piece = ? AND "
                             "type IN ('keypitch','keymode')", (pid,)).fetchall())
    kp, km = meta.get("keypitch"), meta.get("keymode")
    if kp in _KNOWN and km in ("major", "minor"):
        return km, f"{kp} {km}"
    if areas:
        parts = areas[0][2].split()
        return (parts[1] if len(parts) > 1 else "major"), areas[0][2]
    return "major", "C major"


def _area_key(bar: int, areas: list, default: str) -> str:
    for lo, hi, key in areas:
        if lo <= bar <= hi:
            return key
    return default


def _has_table(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND "
                        "name = ?", (name,)).fetchone() is not None


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 cadences + sections for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"cadences: {build_cadences(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
