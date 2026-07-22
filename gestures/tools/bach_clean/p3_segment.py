"""Phase 3 -- Segment + name. Split each surviving multi-movement file into one piece
per movement (title-count movements, cut at the largest seams), rebase every trailing
movement to bar 1 / offset 0, and assign each resulting piece its ``occasion`` (tMeta)
and ``name`` (spec S2/S3).

Note count is conserved across a split: notes are *moved* (UPDATE track + rebased
Offset/rawOffset/bar), never copied or dropped. Attacca / container files
(``n_movements == 1``) are named whole and never cut (operator ruling 2026-07-22).
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import identity
from tools.bach_clean.plan import PiecePlan

_HUGE: float = 1e18


def run(conn: sqlite3.Connection, plans: dict[int, PiecePlan]) -> dict[str, int]:
    """Split multi-movement files and name every kept piece. Returns a report."""
    report = {"files_split": 0, "new_pieces": 0, "named": 0, "flagged": 0}
    for pl in plans.values():
        if not pl.kept:
            continue
        if pl.n_movements >= 2:
            new_ids = _split(conn, pl)
            report["files_split"] += 1
            report["new_pieces"] += len(new_ids)
            for i, npid in enumerate([pl.piece_id, *new_ids]):
                if npid != pl.piece_id and pl.bwv is not None:
                    conn.execute("INSERT INTO tMeta (piece, type, value) VALUES (?, 'bwv', ?)",
                                 (npid, pl.bwv))
                _name(conn, npid, pl, pl.occasions[i], report)
        else:
            occ = pl.occasions[0] if pl.occasions else None
            _name(conn, pl.piece_id, pl, occ, report)
    conn.commit()
    return report


def _chosen_cuts(pl: PiecePlan) -> list[float]:
    """The ``n_movements - 1`` cut onsets: the largest-silence seams, by onset."""
    need = pl.n_movements - 1
    top = sorted(pl.seams, key=lambda s: s[1], reverse=True)[:need]
    return sorted(onset for onset, _dur in top)


def _split(conn: sqlite3.Connection, pl: PiecePlan) -> list[int]:
    """Create the trailing movements as new pieces; return their ids (movement 1..)."""
    cuts = _chosen_cuts(pl)
    bounds = [0.0, *cuts, _HUGE]
    tracks = conn.execute(
        "SELECT ID, number, name, instrument FROM tTrack WHERE piece = ?",
        (pl.piece_id,)).fetchall()
    new_ids: list[int] = []
    for i in range(1, pl.n_movements):
        lo, hi = bounds[i], bounds[i + 1]
        npid = _new_piece(conn, pl, i)
        start_bar = conn.execute(
            "SELECT MIN(n.bar) FROM tNote n JOIN tTrack t ON n.track = t.ID "
            "WHERE t.piece = ? AND n.Offset >= ? AND n.Offset < ?",
            (pl.piece_id, lo, hi)).fetchone()[0] or 1
        for tid, number, name, instr in tracks:
            ntid = conn.execute(
                "INSERT INTO tTrack (piece, number, name, instrument) VALUES (?,?,?,?)",
                (npid, number, name, instr)).lastrowid
            conn.execute(
                "UPDATE tNote SET track = ?, Offset = Offset - ?, rawOffset = rawOffset - ?, "
                "bar = bar - ? + 1 WHERE track = ? AND Offset >= ? AND Offset < ?",
                (ntid, lo, lo, start_bar, tid, lo, hi))
        new_ids.append(npid)
    conn.execute("DELETE FROM tTrack WHERE piece = ? AND ID NOT IN "
                 "(SELECT DISTINCT track FROM tNote)", (pl.piece_id,))
    return new_ids


def _new_piece(conn: sqlite3.Connection, pl: PiecePlan, i: int) -> int:
    npid = conn.execute(
        "INSERT INTO tPiece (sourceFile, origin, path, file, composer) "
        "SELECT sourceFile || '::mvt' || ?, origin, path, file, composer "
        "FROM tPiece WHERE ID = ?", (i, pl.piece_id)).lastrowid
    # a trailing movement inherits the parent's meter/key/tempo meta (a P&F's
    # movements share the work's meter closely; catalogue cross-check is secondary).
    conn.execute(
        "INSERT INTO tMeta (piece, type, value) SELECT ?, type, value FROM tMeta "
        "WHERE piece = ? AND type IN ('timenum','timeden','tempo','authkey','keypitch','keymode')",
        (npid, pl.piece_id))
    return npid


def _name(conn: sqlite3.Connection, pid: int, pl: PiecePlan, occasion: str | None,
          report: dict[str, int]) -> None:
    """Set ``occasion`` (tMeta) + ``name`` (tPiece); NULL name + flag if un-nameable."""
    if occasion is not None:
        conn.execute("INSERT INTO tMeta (piece, type, value) VALUES (?, 'occasion', ?)",
                     (pid, occasion))
    if occasion is not None and pl.authkey is not None and pl.bwv is not None:
        name = identity.build_name(pl.bwv, occasion, pl.authkey)
        conn.execute("UPDATE tPiece SET name = ? WHERE ID = ?", (name, pid))
        report["named"] += 1
    else:
        report["flagged"] += 1
