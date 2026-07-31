"""Schema-agnostic piece read: the one place that chooses between the two readers.

`corpus_reader` speaks the legacy schema and `canonical_reader` the canonical one, and
both return the SAME frozen `Piece`/`Row` types -- which is why the S13 consumer repoint
is a dispatch rather than a rewrite of each digest. Extracted from `piece_digest`, whose
private copy was the first instance of this two-line choice (A007: the second copy is the
one that drifts).

The schema is read from the DB, never from a caller's flag: a `--canonical` switch is a
thing to get wrong, and getting it wrong misjoins ids rather than failing.
"""
from __future__ import annotations

import sqlite3

from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_reader import Piece, load_piece
from analysis.io.corpus_provenance import is_canonical_schema


def load_any(conn: sqlite3.Connection, piece_id: int, *,
             limit: int | None = None) -> Piece:
    """The piece (legacy) or movement (canonical), read through the right reader.

    `limit` caps to an opening window of that many notes, applied AFTER ordering; None
    reads the whole piece. On the canonical path `piece_id` is a MOVEMENT id -- the two
    id spaces are unrelated, which is what the provenance gate exists to catch.
    """
    reader = load_movement if is_canonical_schema(conn) else load_piece
    return reader(conn, piece_id, limit=limit)
