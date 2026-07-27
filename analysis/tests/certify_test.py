"""Falsifiable tests for the T7 faithfulness checks (spec T7, E007): each check must FLAG a
synthetic violation (count > 0) and pass a clean row-set (count == 0)."""
from __future__ import annotations

import sqlite3

from analysis.interpret import certify


def _db(schema: str) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(schema)
    return conn


_KEY = ("CREATE TABLE tMeta(piece INT,type TEXT,value TEXT);"
        "CREATE TABLE tKeyArea(piece INT,bar_lo INT,key TEXT,mode TEXT);")


def check_home_anchor_flags_wrong_opening_key() -> None:
    bad = _db(_KEY)
    bad.executemany("INSERT INTO tMeta VALUES(?,?,?)", [(1, "keypitch", "G"), (1, "keymode", "major")])
    bad.execute("INSERT INTO tKeyArea VALUES(1,1,'C major','major')")     # G piece, bar-1 says C
    assert certify.home_anchor(bad) == 1
    ok = _db(_KEY)
    ok.executemany("INSERT INTO tMeta VALUES(?,?,?)", [(1, "keypitch", "G"), (1, "keymode", "major")])
    ok.execute("INSERT INTO tKeyArea VALUES(1,1,'G major','major')")
    assert certify.home_anchor(ok) == 0


def check_dominant_lt_flags_missing_leading_tone() -> None:
    schema = "CREATE TABLE tHarmony(local_key TEXT,root_pc INT,quality TEXT,function TEXT);"
    bad = _db(schema)
    bad.execute("INSERT INTO tHarmony VALUES('C major',7,'minor','dominant')")   # G minor: no B
    assert certify.dominant_lt(bad) == 1
    ok = _db(schema)
    ok.execute("INSERT INTO tHarmony VALUES('C major',7,'major','dominant')")     # G major: has B
    assert certify.dominant_lt(ok) == 0


def check_distinctiveness_flags_mislabelled_cell() -> None:
    schema = "CREATE TABLE tPiece(ID INT);CREATE TABLE tCell(df INT,label TEXT);"
    bad = _db(schema)
    bad.executemany("INSERT INTO tPiece VALUES(?)", [(i,) for i in range(100)])
    bad.execute("INSERT INTO tCell VALUES(1,'genre-general')")            # df=1 must be distinctive
    bad.execute("INSERT INTO tCell VALUES(1,'distinctive')")              # this one is correct
    assert certify.distinctiveness(bad) == 1


def check_cell_spans_flags_reversed_only() -> None:
    schema = "CREATE TABLE tCellOccurrence(off_lo REAL,off_hi REAL);"
    bad = _db(schema)
    bad.executemany("INSERT INTO tCellOccurrence VALUES(?,?)",
                    [(2.0, 1.0), (0.0, 0.0), (0.0, 1.0)])     # reversed / zero-len / forward
    assert certify.cell_spans(bad) == 1                       # only the reversed row is a fault


def check_head_count_flags_double_head() -> None:
    schema = "CREATE TABLE tTheme(piece INT,role TEXT);"
    bad = _db(schema)
    bad.executemany("INSERT INTO tTheme VALUES(?,?)", [(1, "head"), (1, "head"), (2, "head")])
    assert certify.head_count(bad) == 1
    ok = _db(schema)
    ok.executemany("INSERT INTO tTheme VALUES(?,?)", [(1, "head"), (1, "subject"), (2, "head")])
    assert certify.head_count(ok) == 0


def check_final_cadence_flags_missing_final() -> None:
    schema = ("CREATE TABLE tPiece(ID INT);CREATE TABLE tTrack(ID INT,piece INT);"
              "CREATE TABLE tNote(track INT);CREATE TABLE tCadence(piece INT,is_final INT);")
    bad = _db(schema)
    bad.execute("INSERT INTO tPiece VALUES(1)")
    bad.execute("INSERT INTO tTrack VALUES(10,1)")
    bad.execute("INSERT INTO tNote VALUES(10)")               # has a note but no final cadence
    assert certify.final_cadence(bad) == 1
    bad.execute("INSERT INTO tCadence VALUES(1,1)")
    assert certify.final_cadence(bad) == 0


def check_class_coverage_flags_out_of_vocab() -> None:
    schema = "CREATE TABLE tPieceClass(piece INT,form_type TEXT,texture TEXT);"
    bad = _db(schema)
    bad.execute("INSERT INTO tPieceClass VALUES(1,'rondo','imitative')")   # 'rondo' not in vocab
    assert certify.class_coverage(bad) == 1
    ok = _db(schema)
    ok.execute("INSERT INTO tPieceClass VALUES(1,'fugue','imitative')")
    assert certify.class_coverage(ok) == 0
