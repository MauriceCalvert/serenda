"""Feature extraction for T6 classification (the read edge, A008). Reads the Tier-1..T5
tables and assembles the pure ``Features`` record per piece. All offset/count-based -- no
``tNote.bar`` (unreliable, #0155)."""
from __future__ import annotations

import sqlite3

from analysis.interpret.piececlass import Features


def features(conn: sqlite3.Connection, pid: int) -> Features:
    counts = [c for (c,) in conn.execute(
        "SELECT COUNT(*) FROM tNote n JOIN tTrack t ON n.track = t.ID WHERE t.piece = ? "
        "GROUP BY n.voice", (pid,))]
    bal_v, ans_v, subj_v = _theme(conn, pid)
    arp, scale, walk, leap, n_fig = _shares(conn, pid)
    return Features(
        occasion=_meta(conn, pid, "occasion"), n_voices=len(counts),
        bal_act=(min(counts) / max(counts)) if counts and max(counts) else 0.0,
        bal_v=bal_v, ans_v=ans_v, dur_dom=_dur_dom(conn, pid),
        ndens=_metric(conn, pid), icad=_icad(conn, pid),
        home_return=_home_return(conn, pid), entries_all=subj_v >= max(len(counts), 1),
        has_answer=ans_v >= 1, arp=arp, scale=scale, walk=walk, leap=leap, n_fig=n_fig)


def _theme(conn: sqlite3.Connection, pid: int) -> tuple[int, int, int]:
    by_voice: dict = {}
    ans: set = set()
    subj: set = set()
    for voice, role, c in conn.execute(
            "SELECT voice, role, COUNT(*) FROM tTheme WHERE piece = ? AND role IN "
            "('subject','answer') GROUP BY voice, role", (pid,)):
        by_voice[voice] = by_voice.get(voice, 0) + c
        (ans if role == "answer" else subj).add(voice)
    total = sum(by_voice.values())
    bal_v = sum(1 for c in by_voice.values() if total and c >= 0.15 * total)
    return bal_v, len(ans), len(subj | ans)


def _shares(conn: sqlite3.Connection, pid: int) -> tuple[float, float, float, float, int]:
    for voice in ("S", "A"):
        rows = conn.execute("SELECT shape, COUNT(*) FROM tFigureShape WHERE piece = ? AND "
                            "voice = ? GROUP BY shape", (pid, voice)).fetchall()
        if rows:
            n = sum(c for _, c in rows)
            sh = {s: c / n for s, c in rows}
            return sh.get("arpeggio", 0.0), sh.get("scale", 0.0), sh.get("walk", 0.0), \
                sh.get("leap", 0.0), n
    return 0.0, 0.0, 0.0, 0.0, 0


def _dur_dom(conn: sqlite3.Connection, pid: int) -> float:
    by_voice: dict = {}
    for voice, count in conn.execute(
            "SELECT voice, count FROM tDurHist WHERE piece = ?", (pid,)):
        by_voice.setdefault(voice, []).append(count)
    return max((max(cs) / sum(cs) for cs in by_voice.values() if sum(cs)), default=0.0)


def _home_return(conn: sqlite3.Connection, pid: int) -> bool:
    secs = dict(conn.execute("SELECT phase, kind FROM tSection WHERE piece = ?", (pid,)))
    exo, con = secs.get("exordium"), secs.get("conclusion")
    return bool(exo and con and exo.split()[0][0] == con.split()[0][0])


def _icad(conn: sqlite3.Connection, pid: int) -> int:
    return conn.execute("SELECT COUNT(*) FROM tCadence WHERE piece = ? AND is_final = 0",
                        (pid,)).fetchone()[0]


def _metric(conn: sqlite3.Connection, pid: int) -> float:
    row = conn.execute("SELECT note_density FROM tPieceMetric WHERE piece = ?", (pid,)).fetchone()
    return float(row[0]) if row and row[0] is not None else 0.0


def _meta(conn: sqlite3.Connection, pid: int, typ: str) -> str | None:
    row = conn.execute("SELECT value FROM tMeta WHERE piece = ? AND type = ? LIMIT 1",
                       (pid, typ)).fetchone()
    return row[0] if row else None
