"""Recompute ``tNote.bar`` from the reliable quantised ``Offset`` + the piece metre
(spec S5 hygiene; finding #0155 / memory tnote-bar-reliability-profile). The upstream
bar is corrupt: sparse stray garbage values on constant-metre pieces (which poison
``max(bar)`` but leave 98%+ of notes correct), and systematically wrong on metre-changing
/ free-metre pieces, where a single ``bar_len`` cannot describe the score.

This scrubs each constant-metre piece to ``bar = floor(Offset / bar_len) + 1`` (the
#0155-validated formula, matching ``analysis/form/form_windows.bar_of``), and FLAGS the
metre-suspect pieces (``tMeta 'bar_unreliable'``) rather than rebar them wrong -- the DB
stores one metre per piece, so their true bars need a per-change ``tTimeSignature`` (a
filed follow-up). Deterministic; ``tNote.bar`` is the only column written.
"""
from __future__ import annotations

import sqlite3

# a piece whose stored bars disagree with the single-metre recompute on more than this
# fraction of notes carries metre changes that the one stored metre cannot describe ->
# flag it, do not rebar it wrong. Constant-metre pieces disagree only on sparse stray
# notes (<=1%, verified in memory tnote-bar-reliability-profile); >1% is the metre-suspect
# set (~66 pieces: variations, free-metre recitatives, multi-metre containers).
_SUSPECT_FRACTION = 0.01


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Rebar constant-metre pieces; flag metre-suspect + degenerate-metre ones. Counts."""
    report = {"rebarred": 0, "flagged_metre": 0, "notes_fixed": 0}
    for pid, num, den in conn.execute(
            "SELECT piece, numerator, denominator FROM tTimeSignature").fetchall():
        assert num > 0 and den > 0, f"piece {pid}: bad metre {num}/{den}"
        if num == 1:                        # a "1/X" metre is not a real signature -- the
            _flag(conn, pid, "degenerate_meter", report)   # metre was mis-derived, so bar
        else:                               # AND beat-strength off it are meaningless
            _rebar_piece(conn, pid, num / den, report)
    conn.commit()
    return report


def _rebar_piece(conn: sqlite3.Connection, pid: int, bar_len: float,
                 report: dict[str, int]) -> None:
    rows = conn.execute(
        "SELECT n.ID, n.Offset, n.bar FROM tNote n JOIN tTrack t ON n.track = t.ID "
        "WHERE t.piece = ?", (pid,)).fetchall()
    if not rows:
        return
    updates = [(int(off // bar_len) + 1, nid) for nid, off, _ in rows]
    disagree = sum(1 for (new, _), (_, _, old) in zip(updates, rows) if new != old)
    if disagree > _SUSPECT_FRACTION * len(rows):
        _flag(conn, pid, "meter_change", report)
        return
    conn.executemany("UPDATE tNote SET bar = ? WHERE ID = ?", updates)
    report["rebarred"] += 1
    report["notes_fixed"] += disagree


def _flag(conn: sqlite3.Connection, pid: int, reason: str, report: dict[str, int]) -> None:
    conn.execute("INSERT INTO tMeta (piece, type, value) VALUES (?, 'bar_unreliable', ?)",
                 (pid, reason))
    report["flagged_metre"] += 1
