"""Canonical-schema loader, yielding the harness's own `Piece`/`Row` types.

`corpus_reader` speaks the LEGACY schema (`tPiece`/`vPiece`); `canonical.db` has no
`vPiece` view (the name is deliberately poisoned so a stale legacy reader fails loudly
rather than misjoining ids -- CLAUDE.md "Musical Analysis"). This module is the
narrow bridge: it reads the canonical schema and returns the SAME frozen dataclasses,
so every downstream digest works on both corpora unchanged. It is NOT the full
consumer repoint of canonical_corpus_spec.md S13 -- it repoints one reader, not the
harness.

Canonical read conventions this honours:
  * the MOVEMENT is the unit; `tEncoding.is_canonical = 1` picks its encoding, and
    note membership is the half-open tick window `tick_lo <= onset_tick < tick_hi`;
  * `onset_tick` is GIVEN and authoritative -- order by it, never by the derived
    `rawOffset`/`Offset`;
  * the read unit is the `(track, channel)` STREAM, which is given, not inferred
    (there is no voice surface: no `tVoice`, no `tNote.voice`);
  * a note that should not sound has a `tNoteJunk` row and is EXCLUDED here;
  * `Duration` is derived from the inter-onset interval, so where a stream is
    polyphonic a held note carries a truncated one. That count is surfaced in the
    header as `durationdoubt` rather than silently dropped: a digest that cares about
    length must read the ratio and say so.
"""
from __future__ import annotations

import sqlite3

from analysis.io.corpus_reader import Piece, Row, pitch_name

# Movement header columns from vMovement -> lowercase keys. The four that overlap the
# legacy `.note` header (notes/timenum/timeden/tempo/tracks) keep their legacy names so
# a consumer's metre helper works on either corpus unchanged.
_HEADER_SQL = """
    SELECT sourceFile, catalog, catalog_number, work_title, movement_title, ordinal,
           notes, tracks, time_num, time_den, tempo_usec, duration_doubt
    FROM vMovement WHERE ID = :movement
"""
# Ordered by the GIVEN onset_tick (never the derived offsets); the -midiNote and
# release_tick components mirror corpus_reader's stable within-onset ordering.
_NOTE_SQL = """
    SELECT n.rawOffset, n.Duration, t.ID, n.channel, n.bar, n.beat, n.midiNote
    FROM tEncoding e
    JOIN tTrack t ON t.source = e.source
    JOIN tNote  n ON n.track = t.ID
                 AND n.onset_tick >= e.tick_lo AND n.onset_tick < e.tick_hi
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE e.movement = :movement AND e.is_canonical = 1 AND j.note IS NULL
    ORDER BY n.onset_tick, -n.midiNote, n.release_tick
"""


def is_canonical_schema(conn: sqlite3.Connection) -> bool:
    """True when `conn` speaks the canonical schema (a `tMovement` table exists).
    Lets a CLI pick the reader from the DB rather than from a flag the caller can
    get wrong."""
    found = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'tMovement'"
    ).fetchone()
    return int(found[0]) > 0


def load_movement(conn: sqlite3.Connection, movement_id: int,
                  *, limit: int | None = None) -> Piece:
    """A canonical movement's header + note rows as the harness's `Piece`.

    `Row.track` is the `(track, channel)` STREAM identity -- the given read unit --
    not a voice. `Row.offset`/`Row.duration` are whole notes, as on the legacy path.
    `limit` caps to an opening window of that many notes, applied AFTER ordering.
    """
    assert limit is None or limit > 0, (
        f"load_movement: limit must be a positive note count or None, got {limit!r}")
    rows = [Row(offset=float(off), midi=int(midi), duration=float(dur),
                track=f"{track}:{channel}", bar=int(bar), beat=float(beat),
                pitch=pitch_name(int(midi)))
            for off, dur, track, channel, bar, beat, midi
            in conn.execute(_NOTE_SQL, {"movement": movement_id})]
    assert rows, (
        f"movement {movement_id}: no notes. Either the id is not a movement, or its "
        f"encoding is not marked is_canonical = 1, or every note carries a tNoteJunk "
        f"row. Check `SELECT * FROM vMovement WHERE ID = {movement_id}`."
    )
    return Piece(piece_id=movement_id, header=_read_header(conn, movement_id),
                 rows=rows if limit is None else rows[:limit])


def _read_header(conn: sqlite3.Connection, movement_id: int) -> dict[str, str]:
    cur = conn.cursor()
    cur.row_factory = sqlite3.Row
    row = cur.execute(_HEADER_SQL, {"movement": movement_id}).fetchone()
    assert row is not None, (
        f"movement {movement_id}: no vMovement row. There is deliberately NO vPiece "
        f"view in canonical.db -- if you meant a legacy corpus, use corpus_reader."
    )
    work = f'{row["catalog"]} {row["catalog_number"]}'.strip()
    return {
        "sourcefile": str(row["sourceFile"] or ""),
        "notes": str(row["notes"] or ""),
        "tracks": str(row["tracks"] or ""),
        "timenum": str(row["time_num"] or ""),
        "timeden": str(row["time_den"] or ""),
        "tempo": str(row["tempo_usec"] or ""),
        "work": work,
        "worktitle": str(row["work_title"] or ""),
        "movementtitle": str(row["movement_title"] or ""),
        "ordinal": str(row["ordinal"] or ""),
        "durationdoubt": str(row["duration_doubt"] or 0),
    }
