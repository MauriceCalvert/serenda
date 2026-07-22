"""Phase 1 -- Identity. Compute the ``PiecePlan`` for every source piece and record
the identity scalars in ``tMeta`` (spec S3 storage: tMeta rows, not a tWork table).

Reads the scope facts (instruments, non-blank track count, compass, note count, seams)
in three grouped queries, joins the catalogue for key + title, resolves movement
occasions, and builds one plan per piece. Persists ``bwv`` / ``authkey`` /
``delete_reason`` to ``tMeta`` so the clean DB records why each piece was kept or cut
(D003: the trace must debug without the source).
"""
from __future__ import annotations

import sqlite3

from tools.bach_clean import identity, occasions
from tools.bach_clean.catalogue import CatEntry
from tools.bach_clean.plan import PiecePlan

_FACTS_SQL = """
    SELECT t.piece, COUNT(DISTINCT t.ID), MIN(n.midiNote), MAX(n.midiNote)
    FROM tTrack t JOIN tNote n ON n.track = t.ID GROUP BY t.piece
"""


def run(conn: sqlite3.Connection, cat: dict[int, CatEntry]) -> dict[int, PiecePlan]:
    """Build and persist plans for all pieces; return {piece_id: PiecePlan}."""
    instr = _group_instruments(conn)
    facts = {p: (nt, lo, hi) for p, nt, lo, hi in conn.execute(_FACTS_SQL)}
    seams = _group_seams(conn)
    plans: dict[int, PiecePlan] = {}
    for pid, sf in conn.execute("SELECT ID, sourceFile FROM tPiece"):
        nt, lo, hi = facts.get(pid, (0, 0, 0))
        bwv = identity.rightmost_bwv(sf)
        ce = cat.get(bwv) if bwv is not None else None
        cat_title = ce.title if ce is not None else ""
        occs = occasions.resolve(identity.basename(sf), cat_title)
        plans[pid] = PiecePlan(
            piece_id=pid, sourcefile=sf, bwv=bwv, foreign=identity.is_foreign(sf),
            inst_ok=bool(instr.get(pid)) and _all_period(instr.get(pid, [])),
            ntracks=nt, min_midi=lo, max_midi=hi, seams=seams.get(pid, ()),
            occasions=tuple(occs), authkey=(ce.key if ce is not None else None),
            cat_title=cat_title)
    _persist(conn, plans)
    return plans


def _all_period(names: list[str]) -> bool:
    from tools.bach_clean.classify import piece_kept
    return piece_kept(names) if names else False


def _group_instruments(conn: sqlite3.Connection) -> dict[int, list[str]]:
    out: dict[int, list[str]] = {}
    for pid, name in conn.execute(
            "SELECT t.piece, i.name FROM tTrack t JOIN tInstrument i ON t.instrument = i.ID"):
        out.setdefault(pid, []).append(name)
    return out


def _group_seams(conn: sqlite3.Connection) -> dict[int, tuple[tuple[float, float], ...]]:
    out: dict[int, list[tuple[float, float]]] = {}
    for pid, off, dur in conn.execute(
            "SELECT piece_id, silence_offset, silence_duration FROM vSeams "
            "ORDER BY piece_id, silence_offset"):
        out.setdefault(pid, []).append((float(off) + float(dur), float(dur)))
    return {p: tuple(v) for p, v in out.items()}


def _persist(conn: sqlite3.Connection, plans: dict[int, PiecePlan]) -> None:
    rows = []
    for pl in plans.values():
        rows.append((pl.piece_id, "bwv", pl.bwv if pl.bwv is not None else -1))
        rows.append((pl.piece_id, "delete_reason", pl.delete_reason or "kept"))
        if pl.authkey is not None:
            rows.append((pl.piece_id, "authkey", pl.authkey))
    conn.executemany("INSERT INTO tMeta (piece, type, value) VALUES (?, ?, ?)", rows)
    conn.commit()
