"""Build a tiny test corpus DB: N random pieces, first M notes of each.

Produces a schema-faithful subset (tPiece, tTrack, tNote, tMeta, and
tTimeSignature if present) so the production loader reads it unchanged --
small enough that DatabaseManager skips its in-memory load and Piece.notes()
is instant. Deterministic given the seed.

    python tools/build_mini.py <src.db> <dst.db> [--pieces N] [--notes M]
                               [--like "%Fugue%" --like "%Invention%"] [--seed S]
"""
import argparse
import logging
import os
import random
import sqlite3
from typing import List, Optional, Tuple

logger = logging.getLogger("build_mini")

# Piece-scoped tables copied for the selected pieces only. tNote is special-cased
# (optionally windowed to the first n_notes/piece).
_PIECE_SCOPED = ("tPiece", "tTrack", "tMeta", "tTimeSignature")

# Global lookup tables copied WHOLE (every row), independent of the piece selection:
# tNote.midiNote -> tScale, tTrack.instrument -> tInstrument, tPiece.composer -> tComposer.
# Without them the loader cannot resolve a note's pitch, a track's instrument, or a
# piece's composer -- the FK targets dangle. The dedicated bach/scarlatti DBs carry them,
# so a subset must too or it is not a schema-faithful extract.
_GLOBAL = ("tScale", "tInstrument", "tComposer")


def _columns(conn: sqlite3.Connection, table: str) -> List[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return [r[1] for r in rows]


def _table_exists(conn: sqlite3.Connection, table: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone()
    return row is not None


def _explicit_indexes(conn: sqlite3.Connection, table: str) -> List[str]:
    """The table's CREATE INDEX statements. PK/UNIQUE auto-indexes (sql IS NULL) are
    recreated with the table, so only the explicit ones are returned."""
    rows = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='index' AND tbl_name=? AND sql IS NOT NULL",
        (table,),
    ).fetchall()
    return [r[0] for r in rows]


def _create_schema(src: sqlite3.Connection, dst: sqlite3.Connection, tables: List[str]) -> None:
    for table in tables:
        row = src.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        assert row is not None, f"source DB has no table {table}"
        dst.execute(row[0])
    dst.commit()


def _insert_rows(dst: sqlite3.Connection, table: str, columns: List[str], rows: List[Tuple]) -> None:
    if not rows:
        return
    placeholders = ", ".join("?" for _ in columns)
    collist = ", ".join(columns)
    dst.executemany(
        f"INSERT INTO {table} ({collist}) VALUES ({placeholders})", rows
    )


def _select_piece_ids(
    src: sqlite3.Connection,
    n_pieces: int,
    like_patterns: Optional[List[str]],
    seed: int,
) -> List[int]:
    if like_patterns:
        clause = " OR ".join("sourceFile LIKE ?" for _ in like_patterns)
        rows = src.execute(
            f"SELECT ID FROM tPiece WHERE {clause}", tuple(like_patterns)
        ).fetchall()
    else:
        rows = src.execute("SELECT ID FROM tPiece").fetchall()
    all_ids = [r[0] for r in rows]
    assert len(all_ids) >= n_pieces, (
        f"only {len(all_ids)} candidate pieces, need {n_pieces} "
        f"(loosen --like or lower --pieces)"
    )
    rng = random.Random(seed)
    return sorted(rng.sample(all_ids, n_pieces))


def _select_notes(
    src: sqlite3.Connection, note_columns: List[str], id_list: str, n_notes: Optional[int]
) -> List[Tuple]:
    """Rows for tNote in note_columns order. n_notes=None -> every note of the selected
    pieces (a full extract); an int -> the first n_notes per piece.

    Both do ONE pass over the source (per-piece queries are catastrophic on a large
    unindexed source). ID-qualified because tTrack also has an ID column."""
    aliased = ", ".join(f"n.{c}" for c in note_columns)
    if n_notes is None:
        return src.execute(
            f"SELECT {aliased} FROM tNote n JOIN tTrack t ON n.track = t.ID "
            f"WHERE t.piece IN ({id_list}) ORDER BY n.ID"
        ).fetchall()
    return src.execute(
        f"SELECT {', '.join(note_columns)} FROM ("
        f"  SELECT {aliased}, ROW_NUMBER() OVER ("
        f"    PARTITION BY t.piece ORDER BY n.rawOffset, -n.midiNote, n.rawDuration"
        f"  ) AS rn"
        f"  FROM tNote n JOIN tTrack t ON n.track = t.ID"
        f"  WHERE t.piece IN ({id_list})"
        f") WHERE rn <= {n_notes}"
    ).fetchall()


def _recreate_indexes(src: sqlite3.Connection, dst: sqlite3.Connection, tables: List[str]) -> None:
    """Recreate each copied table's explicit indexes after the rows are in, so a full
    extract stays queryable (Piece.notes() relies on idx_tNote_track_offset)."""
    for table in tables:
        for sql in _explicit_indexes(src, table):
            dst.execute(sql)


def build_subset(
    src_path: str, dst_path: str, piece_ids: List[int], n_notes: Optional[int] = None
) -> None:
    """Copy a schema-faithful subset into dst_path.

    Global lookup tables (_GLOBAL) are copied whole; piece-scoped tables and tNote are
    restricted to piece_ids. n_notes=None keeps every note (a full extract, matching the
    dedicated bach/scarlatti DBs); a positive int keeps the first n_notes/piece (the tiny
    test corpus). Explicit indexes are recreated so a full extract stays queryable."""
    assert os.path.exists(src_path), f"source db not found: {src_path}"
    assert piece_ids, "no piece ids to extract"
    assert n_notes is None or n_notes > 0, (
        f"n_notes must be a positive count or None (all notes), got {n_notes}"
    )
    if os.path.exists(dst_path):
        os.remove(dst_path)
    src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True)
    dst = sqlite3.connect(dst_path)

    globals_present = [t for t in _GLOBAL if _table_exists(src, t)]
    scoped_present = [t for t in _PIECE_SCOPED if _table_exists(src, t)]
    # Globals first so every FK target exists before its referrer is created.
    tables = globals_present + scoped_present + ["tNote"]
    _create_schema(src, dst, tables)
    id_list = ",".join(str(p) for p in piece_ids)

    for table in globals_present:  # whole lookup tables, not piece-filtered
        columns = _columns(src, table)
        rows = src.execute(f"SELECT {', '.join(columns)} FROM {table}").fetchall()
        _insert_rows(dst, table, columns, rows)

    for table in scoped_present:
        columns = _columns(src, table)
        key = "ID" if table == "tPiece" else "piece"
        rows = src.execute(
            f"SELECT {', '.join(columns)} FROM {table} WHERE {key} IN ({id_list})"
        ).fetchall()
        _insert_rows(dst, table, columns, rows)

    note_columns = _columns(src, "tNote")
    note_rows = _select_notes(src, note_columns, id_list, n_notes)
    _insert_rows(dst, "tNote", note_columns, note_rows)

    _recreate_indexes(src, dst, tables)

    dst.commit()
    dst.close()
    src.close()
    cap = "all" if n_notes is None else f"<= {n_notes}/piece"
    logger.info("%s: %d pieces, %d notes (%s)",
                os.path.basename(dst_path), len(piece_ids), len(note_rows), cap)


def build_mini(
    src_path: str,
    dst_path: str,
    n_pieces: int,
    n_notes: int,
    like_patterns: Optional[List[str]],
    seed: int,
) -> None:
    assert os.path.exists(src_path), f"source db not found: {src_path}"
    src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True)
    piece_ids = _select_piece_ids(src, n_pieces, like_patterns, seed)
    src.close()
    build_subset(src_path, dst_path, piece_ids, n_notes)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src")
    parser.add_argument("dst")
    parser.add_argument("--pieces", type=int, default=50)
    parser.add_argument("--notes", type=int, default=50)
    parser.add_argument("--like", action="append", default=None)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    build_mini(args.src, args.dst, args.pieces, args.notes, args.like, args.seed)


if __name__ == "__main__":
    main()
