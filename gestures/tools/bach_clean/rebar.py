"""Recompute ``tNote.bar`` from the reliable ``Offset`` + the authoritative per-change metre
(``tTimeSignature``, populated from the source MIDI -- #0189). A note's bar accumulates the
full bars of every EARLIER metre segment plus its position within its own segment, so a
piece that changes metre (or opens with a pickup) is barred correctly. Metre changes are
assumed to fall on bar boundaries (they do in the source scores). Deterministic;
``tNote.bar`` is the only column written. Pieces whose metre could not be read from MIDI are
flagged ``bar_unreliable`` by the populate step (``midi_populate``), not here.
"""
from __future__ import annotations

import bisect
import sqlite3

_EPS = 1e-6


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Rebar every piece from its per-change ``tTimeSignature`` segments. Returns counts."""
    report = {"rebarred": 0, "notes_fixed": 0}
    for (pid,) in conn.execute("SELECT ID FROM tPiece").fetchall():
        _rebar_piece(conn, pid, report)
    conn.commit()
    return report


def _rebar_piece(conn: sqlite3.Connection, pid: int, report: dict[str, int]) -> None:
    segs = conn.execute("SELECT onset, numerator, denominator FROM tTimeSignature "
                        "WHERE piece = ? ORDER BY onset", (pid,)).fetchall()
    rows = conn.execute("SELECT n.ID, n.Offset, n.bar FROM tNote n JOIN tTrack t ON "
                        "n.track = t.ID WHERE t.piece = ?", (pid,)).fetchall()
    if not segs or not rows:
        return
    onsets = [float(o) for o, _, _ in segs]
    cum = _cumulative(segs)
    updates = [(_bar_at(float(off), segs, onsets, cum), nid) for nid, off, _ in rows]
    report["notes_fixed"] += sum(1 for (nb, _), (_, _, ob) in zip(updates, rows) if nb != ob)
    conn.executemany("UPDATE tNote SET bar = ? WHERE ID = ?", updates)
    report["rebarred"] += 1


def _cumulative(segs: list) -> list[int]:
    """Bars completed before each segment (metre changes fall on bar boundaries)."""
    cum = [0]
    for k in range(len(segs) - 1):
        bar_len = segs[k][1] / segs[k][2]
        cum.append(cum[-1] + round((segs[k + 1][0] - segs[k][0]) / bar_len))
    return cum


def _bar_at(offset: float, segs: list, onsets: list, cum: list) -> int:
    i = max(bisect.bisect_right(onsets, offset + _EPS) - 1, 0)
    bar_len = segs[i][1] / segs[i][2]
    return cum[i] + int((offset - segs[i][0]) / bar_len + _EPS) + 1
