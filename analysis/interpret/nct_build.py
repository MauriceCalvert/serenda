"""NCT-role driver (spec T3). Consumes Tier-1 ``tNoteDeco`` and Tier-2 ``tHarmony`` +
``tKeyArea``, judges each note against the chord span it sits in, and writes ``tNoteRole``
(role + confidence + R015 flag + local-key degree). Requires the decorator, the key-area
build and the harmonic-grid build to have run first. Dated snapshot (run_date).

    PYTHONPATH=<worktree> python -m analysis.interpret.nct_build \
        --db gestures/corpus/bach_clean.db --run-date 2026-07-22
"""
from __future__ import annotations

import argparse
import sqlite3
import sys

from analysis.decoration.rows import load_piece_notes, piece_ids
from analysis.interpret import nct, nct_context, nct_schema, nct_suspension
from analysis.interpret.chords import chord_pcs

_METHOD = "harmony+deco"
_SPAN_SQL = ("SELECT onset, span, root_pc, quality FROM tHarmony WHERE piece = ? "
             "ORDER BY onset")
_INSERT_SQL = ("INSERT INTO tNoteRole (note_id, piece, role, confidence, flagged, "
               "local_key, local_degree, local_inflection, method, run_date) "
               "VALUES (?,?,?,?,?,?,?,?,?,?)")


def build_roles(db_path: str, run_date: str) -> dict[str, int]:
    """Populate ``tNoteRole`` for every piece; return {'pieces','notes','flagged'}."""
    conn = sqlite3.connect(db_path, timeout=60)
    for tbl in ("tNoteDeco", "tVertical", "tHarmony", "tKeyArea"):
        assert _has_table(conn, tbl), f"{tbl} missing -- run its build first"
    nct_schema.rebuild_roles(conn)
    report = {"pieces": 0, "notes": 0, "flagged": 0}
    for pid in piece_ids(conn):
        notes, flagged = _roles_for(conn, pid, run_date)
        if notes:
            report["pieces"] += 1
            report["notes"] += notes
            report["flagged"] += flagged
    conn.commit()
    conn.close()
    return report


def _roles_for(conn: sqlite3.Connection, pid: int, run_date: str) -> tuple[int, int]:
    notes = load_piece_notes(conn, pid)
    if not notes:
        return 0, 0
    onsets, ends, pcs = _span_arrays(conn, pid)
    ct = _chord_map(notes, onsets, ends, pcs)
    deco = _deco_map(conn, pid)
    areas = conn.execute("SELECT bar_lo, bar_hi, key, mode FROM tKeyArea WHERE piece = ? "
                         "ORDER BY bar_lo", (pid,)).fetchall()
    num, den = _meter(conn, pid)
    pedal = nct_context.pedal_map(notes, nct_context.bass_voice(notes), num / den)
    verts = conn.execute("SELECT offset, voice_hi, voice_lo, consonance FROM tVertical "
                         "WHERE piece = ?", (pid,)).fetchall()
    susp = nct_suspension.suspensions(notes, verts, {k: v[0] for k, v in deco.items()}, num, den)
    rows, flagged = _classify_notes(notes, deco, ct, pedal, susp, areas, pid, run_date)
    conn.executemany(_INSERT_SQL, rows)
    return len(rows), flagged


def _classify_notes(notes: list, deco: dict, ct: dict, pedal: dict, susp: set,
                    areas: list, pid: int, run_date: str) -> tuple[list, int]:
    rows: list = []
    for vnotes in nct_context.ordered_voices(notes).values():
        for i, n in enumerate(vnotes):
            prev = vnotes[i - 1] if i else None
            nxt = vnotes[i + 1] if i + 1 < len(vnotes) else None
            role, flag = _decide(n, prev, nxt, deco, ct, pedal, susp)
            key, deg, infl = nct_context.local_degree(n.bar, areas, n.midi)
            rows.append((n.note_id, pid, role.role, role.confidence, int(flag),
                         key, deg, infl, _METHOD, run_date))
    return rows, sum(r[4] for r in rows)


def _decide(n, prev, nxt, deco: dict, ct: dict, pedal: dict,
            susp: set) -> tuple[nct.NoteRole, bool]:
    approach = deco[prev.note_id][0] if prev else None
    departure = deco[n.note_id][0]
    if n.note_id in susp:
        return nct.NoteRole("suspension", 0.8), False  # sanctioned dissonance (R015)
    ctn = ct[n.note_id]
    if ctn is None:
        return nct.NoteRole("chord", 0.0), False       # no harmony to judge against
    role = nct.classify(ctn, approach, departure, deco[n.note_id][1],
                        bool(prev and ct.get(prev.note_id)),
                        bool(nxt and ct.get(nxt.note_id)), pedal[n.note_id])
    return role, nct.r015_flagged(role.role, approach, departure)


def _span_arrays(conn: sqlite3.Connection, pid: int) -> tuple[list, list, list]:
    rows = conn.execute(_SPAN_SQL, (pid,)).fetchall()
    onsets = [float(o) for o, _s, _r, _q in rows]
    ends = [float(o) + float(s) for o, s, _r, _q in rows]
    return onsets, ends, [chord_pcs(int(r), q) for _o, _s, r, q in rows]


def _chord_map(notes: list, onsets: list, ends: list, pcs: list) -> dict[int, bool | None]:
    out: dict[int, bool | None] = {}
    for n in notes:
        cp = nct_context.chord_pcs_at(n.offset, onsets, ends, pcs)
        out[n.note_id] = None if cp is None else (n.midi % 12) in cp
    return out


def _deco_map(conn: sqlite3.Connection, pid: int) -> dict[int, tuple]:
    return {int(nid): (mel, float(bs)) for nid, mel, bs in conn.execute(
        "SELECT note_id, mel_interval, beat_strength FROM tNoteDeco WHERE piece = ?", (pid,))}


def _meter(conn: sqlite3.Connection, pid: int) -> tuple[int, int]:
    """The coarsest metre (largest bar length) for the pedal bar-length -- avoids the tiny
    anacrusis metre a pickup piece lists first; a pedal must span at least a full bar."""
    segs = conn.execute("SELECT numerator, denominator FROM tTimeSignature WHERE piece = ?",
                        (pid,)).fetchall()
    return max(segs, key=lambda s: s[0] / s[1]) if segs else (4, 4)


def _has_table(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND "
                        "name = ?", (name,)).fetchone() is not None


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 NCT roles for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"nct-roles: {build_roles(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
