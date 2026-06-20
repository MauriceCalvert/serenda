"""Build a tiny test corpus DB: N random pieces, first M notes of each.

Produces a schema-faithful subset (tPiece, tTrack, tNote, tMeta, and
tTimeSignature if present) so the production loader reads it unchanged --
small enough that DatabaseManager skips its in-memory load and Piece.notes()
is instant. Deterministic given the seed.

    python tools/build_mini.py <src.db> <dst.db> [--pieces N] [--notes M]
                               [--like "%Fugue%" --like "%Invention%"] [--seed S]
"""
import argparse
import os
import random
import sqlite3
from typing import List, Optional, Tuple

# Tables copied verbatim (per selected piece). tNote is special-cased (LIMIT M).
_PIECE_SCOPED = ("tPiece", "tTrack", "tMeta", "tTimeSignature")


def _columns(conn: sqlite3.Connection, table: str) -> List[str]:
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    return [r[1] for r in rows]


def _table_exists(conn: sqlite3.Connection, table: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone()
    return row is not None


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


def build_mini(
    src_path: str,
    dst_path: str,
    n_pieces: int,
    n_notes: int,
    like_patterns: Optional[List[str]],
    seed: int,
) -> None:
    assert os.path.exists(src_path), f"source db not found: {src_path}"
    if os.path.exists(dst_path):
        os.remove(dst_path)
    src = sqlite3.connect(f"file:{src_path}?mode=ro", uri=True)
    dst = sqlite3.connect(dst_path)

    tables = [t for t in _PIECE_SCOPED if _table_exists(src, t)] + ["tNote"]
    _create_schema(src, dst, tables)

    piece_ids = _select_piece_ids(src, n_pieces, like_patterns, seed)
    id_list = ",".join(str(p) for p in piece_ids)

    note_columns = _columns(src, "tNote")
    total_notes = 0
    for table in _PIECE_SCOPED:
        if not _table_exists(src, table):
            continue
        columns = _columns(src, table)
        key = "ID" if table == "tPiece" else "piece"
        rows = src.execute(
            f"SELECT {', '.join(columns)} FROM {table} WHERE {key} IN ({id_list})"
        ).fetchall()
        _insert_rows(dst, table, columns, rows)

    # tNote: first n_notes per piece, ordered like the production loader.
    for piece_id in piece_ids:
        track_rows = src.execute(
            "SELECT ID FROM tTrack WHERE piece=?", (piece_id,)
        ).fetchall()
        track_ids = [r[0] for r in track_rows]
        if not track_ids:
            continue
        track_list = ",".join(str(t) for t in track_ids)
        note_rows = src.execute(
            f"SELECT {', '.join(note_columns)} FROM tNote "
            f"WHERE track IN ({track_list}) "
            f"ORDER BY rawOffset, -midiNote, rawDuration LIMIT {n_notes}"
        ).fetchall()
        _insert_rows(dst, "tNote", note_columns, note_rows)
        total_notes += len(note_rows)

    dst.commit()
    dst.close()
    src.close()
    print(f"{os.path.basename(dst_path)}: {len(piece_ids)} pieces, {total_notes} notes "
          f"(<= {n_notes}/piece), like={like_patterns}")


def main() -> None:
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
