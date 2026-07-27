"""Thematic driver (spec T5): from the Tier-1 ``tNoteDeco.mel_interval`` streams, take the
head (opening of the earliest-onset voice), find its restatements across all voices
(subject entries), and mark the first entry in another voice as the imitative answer.
Writes ``tTheme``. Requires the decorator. Dated snapshot. (Episode / ritornello /
countersubject are the subjective verify tail -- deferred; see the T5 log.)

    PYTHONPATH=<worktree> python -m analysis.interpret.theme_build \
        --db gestures/corpus/bach_clean.db --run-date 2026-07-23
"""
from __future__ import annotations

import argparse
import sqlite3
import sys

from analysis.decoration.rows import piece_ids
from analysis.interpret import theme, theme_schema

_METHOD = "head-restatement"
_CONF = {"exact": 0.85, "contour": 0.5}
_EPS = 1e-9


def build_themes(db_path: str, run_date: str) -> dict[str, int]:
    """Populate ``tTheme`` for every piece; return counts by role."""
    conn = sqlite3.connect(db_path, timeout=60)
    assert _has_table(conn, "tNoteDeco"), "tNoteDeco missing -- run the decorator first"
    theme_schema.rebuild_theme(conn)
    report = {"pieces": 0, "head": 0, "subject": 0, "answer": 0}
    for pid in piece_ids(conn):
        if _themes_for(conn, pid, run_date, report):
            report["pieces"] += 1
    conn.commit()
    conn.close()
    return report


def _themes_for(conn: sqlite3.Connection, pid: int, run_date: str, report: dict) -> bool:
    streams = _voice_streams(conn, pid)
    if not streams:
        return False
    head_voice, head, head_lo, head_hi = _pick_head(streams)
    if head is None:
        return False
    allow_contour = theme.is_shapely(head)
    matches = [m for voice, ivs, offs in streams
               for m in theme.restatements(head, voice, ivs, offs, allow_contour)
               if not (voice == head_voice and abs(m.off_lo - head_lo) < _EPS)]
    conn.executemany(
        "INSERT INTO tTheme (piece, voice, off_lo, off_hi, role, ref_lo, ref_hi, method, "
        "confidence, run_date) VALUES (?,?,?,?,?,?,?,?,?,?)",
        _rows(pid, head_voice, head_lo, head_hi, matches, run_date, report))
    return True


def _rows(pid: int, head_voice, head_lo: float, head_hi: float, matches: list,
          run_date: str, report: dict) -> list[tuple]:
    report["head"] += 1
    rows = [(pid, head_voice, head_lo, head_hi, "head", head_lo, head_hi, _METHOD, 0.9,
             run_date)]
    answered = False
    for m in sorted(matches, key=lambda x: (x.off_lo, str(x.voice))):
        role, conf = "subject", _CONF[m.quality]
        if not answered and m.voice != head_voice:
            role, conf, answered = "answer", 0.5, True
        report[role] += 1
        rows.append((pid, m.voice, m.off_lo, m.off_hi, role, head_lo, head_hi, _METHOD,
                     conf, run_date))
    return rows


def _pick_head(streams: list[tuple]) -> tuple:
    voice, ivs, offs = min(streams, key=lambda s: s[2][0])
    hv = theme.head_ivs(ivs)
    return (voice, hv, offs[0], offs[theme.HEAD]) if hv is not None else (voice, None, 0.0, 0.0)


def _voice_streams(conn: sqlite3.Connection, pid: int) -> list[tuple]:
    streams: dict[str | None, tuple[list, list]] = {}
    for voice, mel, off in conn.execute(
            "SELECT n.voice, d.mel_interval, n.Offset FROM tNote n JOIN tTrack t ON "
            "n.track = t.ID JOIN tNoteDeco d ON d.note_id = n.ID WHERE t.piece = ? "
            "ORDER BY n.voice, n.Offset, n.midiNote", (pid,)):    # match line.py's mel_interval
        acc = streams.setdefault(voice, ([], []))                # order (Offset, midi)
        acc[0].append(mel)
        acc[1].append(float(off))
    return [(v, ivs, offs) for v, (ivs, offs) in streams.items() if len(offs) > theme.HEAD]


def _has_table(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND "
                        "name = ?", (name,)).fetchone() is not None


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 thematic layer for bach_clean.db")
    ap.add_argument("--db", default="gestures/corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"themes: {build_themes(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
