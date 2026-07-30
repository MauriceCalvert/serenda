"""Invariant 10 -- re-loading an unchanged source reproduces identical rows (S10.10).

Sampled deterministically (every source whose ID leaves remainder 1 modulo the
stride) so the gate is cheap enough to run every build and identical between runs.
The sample re-hashes the file -- a drifted source is caught before its rows are
compared -- then re-derives the given note columns with the INDEPENDENT recount
automaton and compares the totals.
"""
from __future__ import annotations

import hashlib
import os
import sqlite3

from corpus.tools.canonical.certify_recount import recount
from corpus.tools.canonical.certify_types import Violation

_STRIDE = 50           # every 50th source: ~38 files of 1884, seconds not minutes
_OFFSET = 1


def check_determinism(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    sampled = conn.execute(
        "SELECT ID, path, sha256 FROM tSource WHERE ID % ? = ? ORDER BY ID",
        (_STRIDE, _OFFSET)).fetchall()
    found: list[Violation] = []
    for source_id, path, stored_hash in sampled:
        if not os.path.isfile(str(path)):
            found.append(Violation(invariant=10, subject=str(path), message=(
                "is recorded in tSource but is no longer on disk -- the corpus "
                "cannot be reproduced from it")))
            continue
        found += _check_one(conn, source_id=int(source_id), path=str(path),
                            stored_hash=str(stored_hash))
    return found, [f"determinism: {len(sampled)} sources re-read and compared"]


def _check_one(conn: sqlite3.Connection, *, source_id: int, path: str,
               stored_hash: str) -> list[Violation]:
    with open(path, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    if digest != stored_hash:
        return [Violation(invariant=10, subject=path, message=(
            f"sha256 is now {digest[:12]}... but the DB recorded "
            f"{stored_hash[:12]}... -- the source changed since the load"))]
    counted = recount(path=path)
    stored = conn.execute(
        "SELECT t.number, n.midiNote, n.channel, n.velocity, n.onset_tick, "
        "n.release_tick, j.reason, d.doubt FROM tNote n "
        "JOIN tTrack t ON n.track = t.ID "
        "LEFT JOIN tNoteJunk j ON j.note = n.ID "
        "LEFT JOIN tNoteReleaseDoubt d ON d.note = n.ID "
        "WHERE t.source = ? ORDER BY n.ID",
        (source_id,)).fetchall()
    if len(stored) != len(counted.rows):
        return [Violation(invariant=10, subject=path, message=(
            f"re-read yields {len(counted.rows)} notes, the DB holds {len(stored)} "
            f"-- the load is not reproducible"))]
    mismatch = next((i for i, (a, b) in enumerate(zip(counted.rows, stored))
                     if tuple(a) != tuple(b)), None)
    if mismatch is None:
        return []
    return [Violation(invariant=10, subject=path, message=(
        f"note {mismatch} differs on re-read: file says {counted.rows[mismatch]}, "
        f"DB holds {tuple(stored[mismatch])}"))]
