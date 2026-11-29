"""Falsifiable checks for the staged-slice reader (`analysis.io.mined_slice`).

Extracted from `tools/research/mine_chord_quality.py` when a second mine needed the same population,
and untested where it came from -- so the rejects are written here for the first time. Each
is a way a stale or malformed slice could resolve to the wrong music SILENTLY: movement ids
are assigned by the corpus build, so a slice staged against an earlier generation addresses
different movements through ids that are all present.

The fixture DB is local rather than `provenance_fixture.make_canonical`, because this reader
needs `vMovement` to carry the catalogue columns and that fixture's view is `SELECT ID`.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path

import pytest

from analysis.io import mined_slice
from analysis.io.corpus_provenance import stamp_of, to_json

_DERIVATIONS: tuple[tuple[str, str, str], ...] = (
    ("load", "2.0.0", "2026-08-03T17:58:17"),
    ("select", "2.0.0", "2026-08-03T17:58:17"),
)


def _db(path: Path, ids: list[int],
        derivations: tuple[tuple[str, str, str], ...] = _DERIVATIONS) -> str:
    """A canonical-schema corpus carrying only what this reader touches."""
    conn = sqlite3.connect(str(path))
    conn.execute("CREATE TABLE tMovement (ID INTEGER PRIMARY KEY, catalog TEXT, "
                 "catalog_number INT)")
    conn.execute("CREATE TABLE tDerivation (ID INTEGER PRIMARY KEY, pass TEXT NOT NULL, "
                 "version TEXT NOT NULL, ran_at TEXT NOT NULL, UNIQUE (pass, version))")
    conn.executemany("INSERT INTO tDerivation (pass, version, ran_at) VALUES (?, ?, ?)",
                     list(derivations))
    conn.executemany("INSERT INTO tMovement (ID, catalog, catalog_number) VALUES (?, ?, ?)",
                     [(i, "BWV", 800 + i) for i in ids])
    conn.execute("CREATE VIEW vMovement AS SELECT ID, catalog, catalog_number FROM tMovement")
    conn.commit()
    conn.close()
    return str(path)


def _stage(monkeypatch, tmp_path: Path, *, db: str, movements: list[int],
           stamp_db: str | None = None) -> None:
    """Write a `provenance.json` for slice 'x' and point `mined_dir` at it."""
    home = tmp_path / "x"
    home.mkdir(exist_ok=True)
    conn = sqlite3.connect(stamp_db or db)
    record = {"corpus": to_json(stamp_of(conn, stamp_db or db)), "movements": movements}
    conn.close()
    (home / "provenance.json").write_text(json.dumps(record), encoding="utf-8")
    monkeypatch.setattr(mined_slice, "mined_dir", lambda name: str(tmp_path / name))


def check_a_staged_slice_resolves_to_its_works(monkeypatch, tmp_path) -> None:
    """The happy path: ids in, `{id: "BWV 801"}` out, stamps agreeing."""
    db = _db(tmp_path / "canonical.db", [1, 2, 3])
    _stage(monkeypatch, tmp_path, db=db, movements=[1, 3])
    conn = sqlite3.connect(db)
    assert mined_slice.slice_movements(conn=conn, db=db, slice_name="x") == {
        1: "BWV 801", 3: "BWV 803"}


def check_a_slice_staged_against_another_generation_is_refused(monkeypatch, tmp_path) -> None:
    """REJECT: a rebuild reassigns movement ids, so the same ids address different music.

    Membership cannot catch this -- every id is PRESENT -- which is why the stamp is checked
    before a single one is used."""
    (tmp_path / "old").mkdir()
    older = _db(tmp_path / "old" / "canonical.db", [1, 2, 3],
                derivations=(("load", "2.0.0", "2026-07-01T09:00:00"),))
    db = _db(tmp_path / "canonical.db", [1, 2, 3])
    _stage(monkeypatch, tmp_path, db=db, movements=[1, 3], stamp_db=older)
    conn = sqlite3.connect(db)
    with pytest.raises(AssertionError, match="DIFFERENT corpus generation"):
        mined_slice.slice_movements(conn=conn, db=db, slice_name="x")


def check_an_id_absent_from_the_corpus_is_refused(monkeypatch, tmp_path) -> None:
    """REJECT: a matching stamp and a missing id means one of the two is corrupt. Returning
    the ids that DID resolve would silently narrow the population instead."""
    db = _db(tmp_path / "canonical.db", [1, 2])
    _stage(monkeypatch, tmp_path, db=db, movements=[1, 9])
    conn = sqlite3.connect(db)
    with pytest.raises(AssertionError, match="absent from"):
        mined_slice.slice_movements(conn=conn, db=db, slice_name="x")


def check_an_unmined_slice_and_an_empty_one_are_both_refused(monkeypatch, tmp_path) -> None:
    """REJECT: a slice that was never staged is not an empty population, and a staged one
    with no movements is not a population either."""
    db = _db(tmp_path / "canonical.db", [1])
    conn = sqlite3.connect(db)
    monkeypatch.setattr(mined_slice, "mined_dir", lambda name: str(tmp_path / name))
    with pytest.raises(AssertionError, match="has no"):
        mined_slice.slice_movements(conn=conn, db=db, slice_name="never-mined")
    _stage(monkeypatch, tmp_path, db=db, movements=[])
    with pytest.raises(AssertionError, match="non-empty list"):
        mined_slice.slice_movements(conn=conn, db=db, slice_name="x")


def check_a_slice_name_cannot_escape_the_mined_directory() -> None:
    """A slice is a NAME, never a path -- `paths.mined_dir` joins it and normalises, so a
    separator escapes `data/mined/` entirely.

    REJECT, and it was live: the guard read `os.sep not in slice_name`, which on Windows is
    the backslash alone, so a forward-slashed `../other` walked straight through it.
    """
    assert mined_slice.provenance_path(slice_name="preludes").endswith(
        str(Path("data") / "mined" / "preludes" / "provenance.json"))
    for escape in ("../other", "..\\other", "a/b", os.pardir, os.curdir):
        with pytest.raises(AssertionError, match="slice"):
            mined_slice.provenance_path(slice_name=escape)
