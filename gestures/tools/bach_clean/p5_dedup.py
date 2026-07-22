"""Phase 5 -- Dedup. Duplicate encodings are common (``BWV846`` alone maps to 7 DB
ids). Cluster surviving pieces by ``(BWV, occasion, note-count +-2%)`` -- note count
alone collides across unrelated works, so it must be anchored to the work identity
(spec S5). Within a cluster keep one canonical encoding and delete the rest.

Canonical order (best first): a per-piece file beats a collection-extract, then higher
track count (more voices resolved), then lower quantise error, then higher note count
(guards against truncated encodings).
"""
from __future__ import annotations

import collections
import re
import sqlite3
from dataclasses import dataclass

from tools.bach_clean.constants import DEDUP_TOL

_EXTRACT_RE = re.compile(r"^bwv\d+\.mid$|BWV\s*\d+\s*-\s*\d+", re.IGNORECASE)


@dataclass(frozen=True)
class _Enc:
    pid: int
    sourcefile: str
    notes: int
    tracks: int


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Delete redundant duplicate encodings; return {'clusters','deleted'}."""
    groups: dict[tuple[int, str], list[_Enc]] = collections.defaultdict(list)
    for pid, sf, bwv, occ, notes, tracks in _facts(conn):
        if bwv is None or occ is None:
            continue                     # un-clusterable (flagged) -- never deduped
        groups[(bwv, occ)].append(_Enc(pid, sf, notes, tracks))
    deleted = clusters = 0
    for encs in groups.values():
        for cluster in _cluster_by_notes(encs):
            if len(cluster) < 2:
                continue
            clusters += 1
            canonical = min(cluster, key=lambda e: _rank(conn, e))
            for e in cluster:
                if e.pid != canonical.pid:
                    conn.execute("DELETE FROM tPiece WHERE ID = ?", (e.pid,))
                    deleted += 1
    conn.commit()
    return {"clusters": clusters, "deleted": deleted}


def _facts(conn: sqlite3.Connection):
    return conn.execute("""
        SELECT p.ID, p.sourceFile,
               (SELECT value FROM tMeta WHERE piece = p.ID AND type = 'bwv' LIMIT 1),
               (SELECT value FROM tMeta WHERE piece = p.ID AND type = 'occasion' LIMIT 1),
               (SELECT COUNT(*) FROM tNote n JOIN tTrack t ON n.track = t.ID WHERE t.piece = p.ID),
               (SELECT COUNT(*) FROM tTrack t WHERE t.piece = p.ID)
        FROM tPiece p""").fetchall()


def _cluster_by_notes(encs: list[_Enc]) -> list[list[_Enc]]:
    """Greedily group encodings whose note counts lie within +-2% of a cluster anchor."""
    out: list[list[_Enc]] = []
    for e in sorted(encs, key=lambda x: x.notes):
        anchor = next(
            (c for c in out
             if abs(e.notes - c[0].notes) <= DEDUP_TOL * max(e.notes, c[0].notes, 1)),
            None)
        if anchor is None:
            out.append([e])
        else:
            anchor.append(e)
    return out


def _rank(conn: sqlite3.Connection, e: _Enc) -> tuple[int, int, float, int]:
    """Canonical sort key (ascending = better): per-piece<extract, more tracks, lower
    quantise error, more notes."""
    extract = 1 if _EXTRACT_RE.search(e.sourcefile.replace("\\", "/").split("/")[-1]) else 0
    qerr = conn.execute(
        "SELECT COALESCE(AVG(quantiseError), 0) FROM vNote WHERE Piece = ?", (e.pid,)
    ).fetchone()[0]
    return (extract, -e.tracks, float(qerr), -e.notes)
