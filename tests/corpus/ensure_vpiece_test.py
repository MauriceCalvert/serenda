"""Falsifiable tests for ensure_vpiece (copy missing tables + recreate views)."""
import sqlite3

import pytest

from corpus.tools.ensure_vpiece import _DEP_TABLES, _DEP_VIEWS, ensure_corpus, ensure_db


def _make_reference(path: str) -> None:
    con = sqlite3.connect(path)
    for table in _DEP_TABLES:
        con.execute(f"CREATE TABLE {table} (ID INTEGER PRIMARY KEY, name TEXT)")
        con.execute(f"INSERT INTO {table} (ID, name) VALUES (1, 'a'), (2, 'b')")
    con.execute("CREATE VIEW vNote AS SELECT 1 AS x")
    con.execute("CREATE VIEW vPiece AS SELECT 1 AS ID, 'g' AS inferpitch, 'major' AS infermode")
    con.commit()
    con.close()


def check_ensure_db_copies_tables_and_views(tmp_path) -> None:
    ref_path = str(tmp_path / "ref.db")
    tgt_path = str(tmp_path / "tgt.db")
    _make_reference(ref_path)
    sqlite3.connect(tgt_path).close()  # empty target, missing everything
    ref = sqlite3.connect(ref_path)
    copied = ensure_db(tgt_path, ref)
    ref.close()
    assert copied == len(_DEP_TABLES), copied
    tgt = sqlite3.connect(tgt_path)
    names = {r[0] for r in tgt.execute("SELECT name FROM sqlite_master")}
    assert set(_DEP_TABLES) <= names, names
    assert set(_DEP_VIEWS) <= names, names
    assert tgt.execute("SELECT count(*) FROM tComposer").fetchone()[0] == 2
    tgt.close()


def check_ensure_db_is_idempotent(tmp_path) -> None:
    ref_path = str(tmp_path / "ref.db")
    tgt_path = str(tmp_path / "tgt.db")
    _make_reference(ref_path)
    sqlite3.connect(tgt_path).close()
    ref = sqlite3.connect(ref_path)
    ensure_db(tgt_path, ref)
    assert ensure_db(tgt_path, ref) == 0, "second run copies no tables"
    ref.close()


def check_ensure_corpus_skips_non_legacy_db(tmp_path) -> None:
    # canonical.db carries no tPiece; the sweep must leave it untouched
    # (canonical_corpus_spec.md section 12) -- sweeping bach.db's vPiece into the
    # from-scratch schema was the confirmed hazard. A legacy DB in the same
    # dir must still be served.
    ref_path = str(tmp_path / "bach.db")
    _make_reference(ref_path)
    legacy_path = str(tmp_path / "telemann.db")
    con = sqlite3.connect(legacy_path)
    con.execute("CREATE TABLE tPiece (ID INTEGER PRIMARY KEY)")
    con.commit()
    con.close()
    canonical_path = str(tmp_path / "canonical.db")
    con = sqlite3.connect(canonical_path)
    con.execute("CREATE TABLE tWork (ID INTEGER PRIMARY KEY)")
    con.commit()
    con.close()
    ensure_corpus(str(tmp_path), ref_path)
    con = sqlite3.connect(canonical_path)
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master")}
    con.close()
    assert names == {"tWork"}, f"canonical.db was written by the sweep: {names}"
    con = sqlite3.connect(legacy_path)
    names = {r[0] for r in con.execute("SELECT name FROM sqlite_master")}
    con.close()
    assert set(_DEP_VIEWS) <= names, names
    assert set(_DEP_TABLES) <= names, names


def check_ensure_db_refuses_bach_target(tmp_path) -> None:
    # bach.db is retired read-only (SPEC section 12); it may be the read-only REFERENCE but
    # never the write target -- even via a non-default --reference sweep, and even
    # though it carries the legacy tPiece schema.
    ref_path = str(tmp_path / "telemann.db")
    _make_reference(ref_path)
    bach_path = str(tmp_path / "bach.db")
    con = sqlite3.connect(bach_path)
    con.execute("CREATE TABLE tPiece (ID INTEGER PRIMARY KEY)")
    con.commit()
    con.close()
    ref = sqlite3.connect(ref_path)
    with pytest.raises(AssertionError, match="retired read-only"):
        ensure_db(bach_path, ref)
    ref.close()


def check_ensure_corpus_rejects_reference_without_infer(tmp_path) -> None:
    # A reference whose vPiece keys off keypitch (not inferpitch/infermode) must
    # be refused rather than propagated.
    ref_path = str(tmp_path / "bach.db")
    con = sqlite3.connect(ref_path)
    con.execute("CREATE VIEW vPiece AS SELECT 1 AS ID, 'g' AS keypitch")
    con.commit()
    con.close()
    with pytest.raises(AssertionError):
        ensure_corpus(str(tmp_path), ref_path)
