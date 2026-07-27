"""Rewrite ``tNote.Offset`` from the recognised raw onset rational (requantisation spec S7
step 4). Part of Phase 6 (hygiene).

The upstream quantiser's vocabulary is binary only (spec S2.1), so triplet and dotted-position
onsets are stored displaced while the truth survives in ``rawOffset``. This phase reads the
rational that value already is and writes it back.

**Offsets only.** ``Duration`` belongs to ``durations``: ``rawDuration`` is a gate time, not a
notated length, so it cannot be recognised the same way (spec S3.6, D7/D8). The two axes have
different error structures and therefore different granularity rules.

Whole-piece granularity (spec D3): a piece is requantised entirely or left untouched. The
skip set is decided upstream by ``provenance`` (``timing_unreliable``) and ``midi_populate``
(``bar_unreliable``) -- this phase never decides per-note salvage, and never deletes (D4).

Writes ``Offset`` and ``Duration`` only. ``bar`` is deliberately NOT written: ``rebar`` runs
after this and derives it from the final ``Offset``, so duplicating its segment-accumulation
formula here would be two sources of truth for one column (spec S5.4).
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import rational
from tools.bach_clean.constants import GRIDS, SKIP_META, TIMING_EPS


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Requantise every unflagged piece from its raw axis. Returns counts."""
    skip = _skip_set(conn)
    report = {"requantised": 0, "requantise_skipped": len(skip), "offsets_changed": 0}
    for (pid,) in conn.execute("SELECT ID FROM tPiece").fetchall():
        if pid not in skip:
            _requantise_piece(conn, pid, report)
    conn.commit()
    return report


def _skip_set(conn: sqlite3.Connection) -> set[int]:
    """Pieces flagged unreadable by an earlier phase (spec S5.4)."""
    marks = ",".join("?" * len(SKIP_META))
    return {int(p) for (p,) in conn.execute(
        f"SELECT DISTINCT piece FROM tMeta WHERE type IN ({marks})", SKIP_META)}


def _requantise_piece(conn: sqlite3.Connection, pid: int, report: dict[str, int]) -> None:
    rows = conn.execute(
        "SELECT n.ID, n.rawOffset, n.Offset FROM tNote n JOIN tTrack t ON n.track = t.ID "
        "WHERE t.piece = ?", (pid,)).fetchall()
    if not rows:
        return
    updates = [_note_update(pid, row, report) for row in rows]
    conn.executemany("UPDATE tNote SET Offset = ? WHERE ID = ?", updates)
    report["requantised"] += 1


def _note_update(pid: int, row: tuple, report: dict[str, int]) -> tuple[float, int]:
    nid, raw_off, old_off = row
    grid = rational.grid_of(float(raw_off), GRIDS, TIMING_EPS)
    assert grid is not None, (
        f"piece {pid} note {nid}: rawOffset {raw_off} fits no grid in {GRIDS}, yet the piece "
        "carries no timing_unreliable flag. provenance and requantise share one predicate "
        "over one GRIDS tuple, so this cannot happen unless the phases ran out of order or "
        "against different constants -- fix the phase order, never widen the grid")
    new_off = float(rational.snap(float(raw_off), grid))
    report["offsets_changed"] += int(new_off != float(old_off))
    return (new_off, nid)
