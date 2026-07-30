"""Falsifiable tests for tools.build_mini.build_subset.

Builds a throwaway source DB with the real corpus shape -- global lookup tables
(tScale/tInstrument/tComposer), piece-scoped tables, explicit indexes -- then
extracts a piece subset both ways and pins each behaviour:

  * global tables are copied WHOLE (drop that and the composer join goes empty);
  * a full extract (n_notes=None) keeps every note of the selected pieces, and a
    windowed extract keeps only the first n_notes/piece (swap them and the counts
    fail);
  * explicit indexes are recreated (drop that and the index-presence check fails);
  * non-selected pieces never leak in.
"""
import sqlite3

import pytest

from corpus.tools.build_mini import build_subset

_SCHEMA = (
    "CREATE TABLE tScale (ID INTEGER PRIMARY KEY, note TEXT, octave INTEGER);"
    "CREATE TABLE tInstrument (ID INTEGER PRIMARY KEY, name TEXT);"
    "CREATE TABLE tComposer (ID INTEGER PRIMARY KEY, Surname TEXT);"
    "CREATE TABLE tPiece (ID INTEGER PRIMARY KEY, sourceFile TEXT, origin TEXT, "
    "  composer INTEGER REFERENCES tComposer(ID));"
    "CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER REFERENCES tPiece(ID), "
    "  instrument INTEGER REFERENCES tInstrument(ID));"
    "CREATE TABLE tMeta (ID INTEGER PRIMARY KEY, piece INTEGER, type TEXT, value);"
    "CREATE TABLE tTimeSignature (ID INTEGER PRIMARY KEY, piece INTEGER, "
    "  numerator INTEGER, denominator INTEGER);"
    "CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER REFERENCES tTrack(ID), "
    "  midiNote INTEGER REFERENCES tScale(ID), Offset REAL, Duration REAL, bar INTEGER, "
    "  beat REAL, rawOffset REAL, rawDuration REAL);"
    "CREATE UNIQUE INDEX SourceOrigin ON tPiece (sourceFile, origin);"
    "CREATE INDEX idx_tTrack_piece ON tTrack(piece);"
    "CREATE UNIQUE INDEX Piece_Meta ON tMeta (piece, type);"
    "CREATE INDEX idx_tTimeSignature_piece ON tTimeSignature(piece);"
    "CREATE INDEX idx_tNote_track_offset ON tNote(track, Offset);"
)


def _notes(track: int, first_id: int) -> str:
    # three notes on one track at rawOffset 0.0/0.25/0.5, so the window keeps the
    # first two deterministically (first_id, first_id+1).
    rows = ", ".join(
        f"({first_id + i}, {track}, {60 + i}, {i * 0.25}, 0.25, 1, {i + 1}, {i * 0.25}, 0.25)"
        for i in range(3)
    )
    return f"INSERT INTO tNote VALUES {rows};"


def _seed(path: str) -> None:
    # composer 3, scale 61, instrument 3 are referenced by NO selected piece: they
    # must still be copied (whole lookup tables), which is what proves _GLOBAL.
    # pieces 1,2 -> composer 2 (Handel); piece 3 -> composer 1 (left out of the subset).
    con = sqlite3.connect(path)
    con.executescript(_SCHEMA)
    con.executescript(
        "INSERT INTO tScale VALUES (60,'C',4),(61,'Cs',4),(62,'D',4),(64,'E',4);"
        "INSERT INTO tInstrument VALUES (1,'Harpsichord'),(2,'Violin'),(3,'Unused');"
        "INSERT INTO tComposer VALUES (1,'Bach'),(2,'Handel'),(3,'Unused');"
        "INSERT INTO tPiece VALUES (1,'a.mid','src',2),(2,'b.mid','src',2),(3,'c.mid','src',1);"
        "INSERT INTO tTrack VALUES (10,1,1),(20,2,1),(30,3,2);"
        "INSERT INTO tMeta (piece,type,value) VALUES (1,'tempo',120),(2,'tempo',100),(3,'tempo',90);"
        "INSERT INTO tTimeSignature (piece,numerator,denominator) VALUES (1,4,4),(2,3,4),(3,2,2);"
        + _notes(10, 100) + _notes(20, 200) + _notes(30, 300)
    )
    con.commit()
    con.close()


def _src(tmp_path) -> str:
    path = str(tmp_path / "src.db")
    _seed(path)
    return path


def _count(con: sqlite3.Connection, sql: str) -> int:
    return con.execute(sql).fetchone()[0]


def check_full_extract_copies_every_note_and_whole_globals(tmp_path) -> None:
    dst = str(tmp_path / "full.db")
    build_subset(_src(tmp_path), dst, [1, 2], None)
    con = sqlite3.connect(dst)
    # every note of pieces 1,2 (3 each); nothing from the unselected piece 3.
    assert _count(con, "SELECT COUNT(*) FROM tNote") == 6
    assert _count(con, "SELECT COUNT(*) FROM tNote WHERE track = 30") == 0
    # only the selected pieces.
    assert {r[0] for r in con.execute("SELECT ID FROM tPiece")} == {1, 2}
    # global lookup tables copied WHOLE, incl. the rows no selected piece references.
    assert _count(con, "SELECT COUNT(*) FROM tComposer") == 3
    assert _count(con, "SELECT COUNT(*) FROM tScale") == 4
    assert _count(con, "SELECT COUNT(*) FROM tInstrument") == 3
    con.close()


def check_full_extract_resolves_composer_fk(tmp_path) -> None:
    dst = str(tmp_path / "full.db")
    build_subset(_src(tmp_path), dst, [1, 2], None)
    con = sqlite3.connect(dst)
    row = con.execute(
        "SELECT c.Surname FROM tPiece p JOIN tComposer c ON p.composer = c.ID WHERE p.ID = 1"
    ).fetchone()
    con.close()
    assert row is not None and row[0] == "Handel", row  # FK does not dangle


def check_full_extract_recreates_explicit_indexes(tmp_path) -> None:
    dst = str(tmp_path / "full.db")
    build_subset(_src(tmp_path), dst, [1, 2], None)
    con = sqlite3.connect(dst)
    names = {r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='index' AND sql IS NOT NULL")}
    con.close()
    assert {"idx_tNote_track_offset", "SourceOrigin", "Piece_Meta",
            "idx_tTimeSignature_piece", "idx_tTrack_piece"} <= names, names


def check_windowed_extract_keeps_first_n_per_piece(tmp_path) -> None:
    dst = str(tmp_path / "win.db")
    build_subset(_src(tmp_path), dst, [1, 2], 2)
    con = sqlite3.connect(dst)
    assert _count(con, "SELECT COUNT(*) FROM tNote") == 4         # 2 per piece
    assert _count(con, "SELECT COUNT(*) FROM tNote WHERE track = 10") == 2
    kept = {r[0] for r in con.execute("SELECT ID FROM tNote WHERE track = 10")}
    assert kept == {100, 101}, kept                              # earliest two, not 102
    assert _count(con, "SELECT COUNT(*) FROM tComposer") == 3     # globals still whole
    con.close()


def check_zero_or_negative_notes_rejected(tmp_path) -> None:
    with pytest.raises(AssertionError):
        build_subset(_src(tmp_path), str(tmp_path / "bad.db"), [1], 0)
