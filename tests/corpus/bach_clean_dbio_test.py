"""Falsifiable tests for the Phase 0 clone (E007, #0200).

Both bach.db and bach_clean.db are journal_mode=wal, so a WAL database is the main file
PLUS its ``-wal``. The clone must therefore clear the TARGET's sidecars before writing --
otherwise SQLite applies the previous target's WAL to the freshly-copied file it does not
belong to, and the build proceeds on a torn hybrid of two corpora.

Every check here fails against the previous implementation (``shutil.copyfile`` with no
sidecar removal), which is reproduced as ``_legacy_copy`` so the reject is explicit rather
than asserted.
"""
from __future__ import annotations

import os
import shutil
import sqlite3
import subprocess
import sys

import pytest

from corpus.tools.bach_clean import dbio

_SRC_PIECES = 500
_OLD_ROWS = 4000

# Writes to the target and dies WITHOUT closing, so the -wal survives uncheckpointed --
# a killed build, which is how the corpus acquired the stale WAL that corrupted it.
_CRASH_WRITER = (
    "import os, sqlite3, sys;"
    "d = sqlite3.connect(sys.argv[1]);"
    "d.execute('PRAGMA journal_mode=wal');"
    "d.execute('CREATE TABLE IF NOT EXISTS tOther (ID INTEGER PRIMARY KEY, payload TEXT)');"
    f"d.executemany('INSERT INTO tOther VALUES (?,?)', [(i, \"x\" * 200) for i in range({_OLD_ROWS})]);"
    "d.commit();"
    "os._exit(1)"
)


def _legacy_copy(src_path: str, dst_path: str) -> None:
    """The PREVIOUS copy_source, kept as the reject fixture (#0200's defect)."""
    if os.path.exists(dst_path):
        os.remove(dst_path)
    shutil.copyfile(src_path, dst_path)


def _make_source(path: str) -> None:
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=wal")
    conn.execute("CREATE TABLE tPiece (ID INTEGER PRIMARY KEY, tag TEXT)")
    conn.executemany("INSERT INTO tPiece VALUES (?,?)",
                     [(i, f"src{i}") for i in range(_SRC_PIECES)])
    conn.commit()
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    conn.close()


def _leave_stale_wal(dst_path: str) -> None:
    subprocess.run([sys.executable, "-c", _CRASH_WRITER, dst_path], check=False)
    assert os.path.exists(dst_path + "-wal"), (
        "fixture is toothless: the crash-writer left no -wal, so there is no stale "
        "sidecar for the clone to trip over."
    )


def check_clone_ignores_a_stale_target_wal(tmp_path) -> None:
    src, dst = str(tmp_path / "src.db"), str(tmp_path / "dst.db")
    _make_source(src)
    _leave_stale_wal(dst)

    dbio.copy_source(src, dst)

    conn = sqlite3.connect(f"file:{dst}?mode=ro", uri=True)
    assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    assert conn.execute("SELECT COUNT(*) FROM tPiece").fetchone()[0] == _SRC_PIECES
    # the previous target's table must not survive into the clone
    assert conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name = 'tOther'").fetchone()[0] == 0
    conn.close()


def check_legacy_file_copy_is_corrupted_by_the_stale_wal(tmp_path) -> None:
    """REJECT fixture: the implementation this replaced must fail the check above.

    Without it the test proves nothing -- a clone that never meets a stale WAL passes
    either way. This is the observed corpus failure in miniature: bach_clean.db came out
    holding 1282 pieces, neither the clean build's 882 nor bach.db's 1883.
    """
    src, dst = str(tmp_path / "src.db"), str(tmp_path / "dst.db")
    _make_source(src)
    _leave_stale_wal(dst)

    _legacy_copy(src, dst)

    conn = sqlite3.connect(dst)
    survived = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name = 'tOther'").fetchone()[0]
    conn.close()
    # The stale WAL is applied over the fresh copy: the OLD target's table reappears in
    # what is supposed to be a clone of the source.
    assert survived == 1, (
        "the reject fixture no longer reproduces #0200 -- if SQLite or the platform has "
        "changed such that a stale WAL is ignored, this test must be rewritten, not deleted."
    )


def check_clone_does_not_mutate_the_source(tmp_path) -> None:
    # Spec S7: the source is pristine and the build is re-runnable. Opening it read-write
    # would checkpoint its WAL, which is a mutation.
    src, dst = str(tmp_path / "src.db"), str(tmp_path / "dst.db")
    _make_source(src)
    before = (os.path.getsize(src), open(src, "rb").read())

    dbio.copy_source(src, dst)

    assert (os.path.getsize(src), open(src, "rb").read()) == before


def check_clone_sanity_rejects_an_unfaithful_copy(tmp_path) -> None:
    # The Phase-0 gate itself must be falsifiable: point it at a "clone" that is not one.
    src, other = str(tmp_path / "src.db"), str(tmp_path / "other.db")
    _make_source(src)
    conn = sqlite3.connect(other)
    conn.execute("CREATE TABLE tPiece (ID INTEGER PRIMARY KEY, tag TEXT)")
    conn.execute("INSERT INTO tPiece VALUES (1, 'lonely')")
    conn.commit()
    conn.close()

    with pytest.raises(AssertionError, match="not faithful"):
        dbio._assert_clone_sane(src, other)
