"""Insert a SourceParse into the canonical DB (A008 imperative edge of phase 0).

Insertion order is fixed -- sources in the caller's order, chunks ascending, then each
chunk's notes in close order and its meta/event rows in seq order -- so autoincrement
ids are deterministic and the S11 byte-identical re-load gate can hold. Only GIVEN
columns and load judgements are written; every derived tNote column stays NULL for the
later stamped passes (S3).
"""
from __future__ import annotations

import sqlite3

from tools.canonical.midi_load.load_rows import ChunkRows, SourceParse


def write_source(conn: sqlite3.Connection, *, parse: SourceParse, derivation: int,
                 imported: str) -> int:
    dup = conn.execute("SELECT ID FROM tSource WHERE path = ?", (parse.path,)).fetchone()
    assert dup is None, (
        f"{parse.path!r} is already loaded (tSource ID {dup[0] if dup else '?'}). "
        f"A source is loaded exactly once; re-loading is a fresh-DB operation (S8.10)."
    )
    cur = conn.execute(
        "INSERT INTO tSource (path, sha256, ppq, midi_format, imported) "
        "VALUES (?, ?, ?, ?, ?)",
        (parse.path, parse.sha256, parse.ppq, parse.midi_format, imported))
    source_id = int(cur.lastrowid)
    for chunk in parse.chunks:
        _write_chunk(conn, chunk=chunk, source_id=source_id, derivation=derivation)
    return source_id


def _write_chunk(conn: sqlite3.Connection, *, chunk: ChunkRows, source_id: int,
                 derivation: int) -> None:
    cur = conn.execute(
        "INSERT INTO tTrack (source, number, name, junk_reason, derivation) "
        "VALUES (?, ?, ?, ?, ?)",
        (source_id, chunk.number, chunk.name, chunk.junk_reason, derivation))
    track_id = int(cur.lastrowid)
    conn.executemany(
        "INSERT INTO tNote (track, midiNote, channel, velocity, onset_tick, "
        "release_tick, junk_reason, release_doubt, derivation) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [(track_id, n.midi_note, n.channel, n.velocity, n.onset_tick, n.release_tick,
          n.junk_reason, n.release_doubt, derivation) for n in chunk.notes])
    conn.executemany(
        "INSERT INTO tTempo (track, seq, at_tick, usec_per_quarter) VALUES (?, ?, ?, ?)",
        [(track_id, r.seq, r.at_tick, r.usec_per_quarter) for r in chunk.tempos])
    conn.executemany(
        "INSERT INTO tTimeSignature (track, seq, at_tick, num, den) "
        "VALUES (?, ?, ?, ?, ?)",
        [(track_id, r.seq, r.at_tick, r.num, r.den) for r in chunk.time_sigs])
    conn.executemany(
        "INSERT INTO tKeySignature (track, seq, at_tick, key) VALUES (?, ?, ?, ?)",
        [(track_id, r.seq, r.at_tick, r.key) for r in chunk.key_sigs])
    conn.executemany(
        "INSERT INTO tEvent (track, seq, at_tick, kind, channel, num, num2, text) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [(track_id, e.seq, e.at_tick, e.kind, e.channel, e.num, e.num2, e.text)
         for e in chunk.events])
