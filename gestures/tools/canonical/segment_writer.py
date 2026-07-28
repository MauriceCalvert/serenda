"""Phase 2's DB edge: given facts read back, and the planned rows written (A008).

Every read here is over GIVEN columns only -- the maximum stored tick, the source's
marker events. The writer inserts tMovement rows (the highest-confidence attestation
sets authority, confidence and title) and one tEncoding per planned window, counting
its notes and its sounding tracks.
"""
from __future__ import annotations

import sqlite3

from tools.canonical.canonical_dbio import window_notes
from tools.canonical.segment_plan import Attestation, best_attestation

_TICK_TABLES = ("tTempo", "tTimeSignature", "tKeySignature", "tEvent")


def source_max_tick(conn: sqlite3.Connection, *, source_id: int) -> int:
    """The largest tick the source stores anywhere -- notes and every event."""
    greatest = conn.execute(
        "SELECT COALESCE(MAX(n.release_tick), 0) FROM tNote n "
        "JOIN tTrack t ON n.track = t.ID WHERE t.source = ?",
        (source_id,)).fetchone()[0]
    for table in _TICK_TABLES:
        value = conn.execute(
            f"SELECT COALESCE(MAX(x.at_tick), 0) FROM {table} x "
            f"JOIN tTrack t ON x.track = t.ID WHERE t.source = ?",
            (source_id,)).fetchone()[0]
        greatest = max(greatest, int(value))
    return int(greatest)


def source_markers(conn: sqlite3.Connection, *, source_id: int,
                   kinds: tuple[str, ...]) -> list[tuple[int, str]]:
    """The source's label events, over the kinds the rules declare (A003).

    Movement labels are not confined to the marker channel: the sweep found them on
    marker, cue, lyric and text. The kinds are data so widening the search is a YAML
    edit, not a code change.
    """
    placeholders = ", ".join("?" for _ in kinds)
    return [(int(r[0]), str(r[1] or "")) for r in conn.execute(
        f"SELECT e.at_tick, e.text FROM tEvent e JOIN tTrack t ON e.track = t.ID "
        f"WHERE t.source = ? AND e.kind IN ({placeholders}) "
        f"ORDER BY e.at_tick, e.track, e.seq", (source_id, *kinds))]


def write_plan(conn: sqlite3.Connection, *,
               claims: dict[tuple[int, int], list[Attestation]],
               windows: list[tuple[int, tuple[int, int], tuple[int, int]]],
               derivation: int) -> tuple[int, int]:
    movement_ids: dict[tuple[int, int], int] = {}
    for (work_id, ordinal), attestations in sorted(claims.items()):
        best = best_attestation(tuple(attestations))
        cur = conn.execute(
            "INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
            "boundary_confidence, derivation) VALUES (?, ?, ?, ?, ?, ?)",
            (work_id, ordinal, best.claim.title, best.claim.authority,
             best.claim.confidence, derivation))
        movement_ids[(work_id, ordinal)] = int(cur.lastrowid)
    encodings = 0
    for source_id, key, (tick_lo, tick_hi) in windows:
        notes = window_notes(conn, source_id=source_id, tick_lo=tick_lo,
                             tick_hi=tick_hi)
        if not notes:
            continue
        conn.execute(
            "INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, "
            "notes) VALUES (?, ?, ?, ?, ?, ?)",
            (movement_ids[key], source_id, tick_lo, tick_hi,
             len({int(n["track"]) for n in notes}), len(notes)))
        encodings += 1
    dropped = _drop_empty_movements(conn)
    return len(movement_ids) - dropped, encodings


def _drop_empty_movements(conn: sqlite3.Connection) -> int:
    """A movement exists BECAUSE notes exist (S10.4): a claim whose every window
    turned out empty leaves no encoding, so the movement row must not survive."""
    cur = conn.execute(
        "DELETE FROM tMovement WHERE ID NOT IN (SELECT movement FROM tEncoding)")
    return int(cur.rowcount)
