"""Phase 0 entry point (spec S8): pure import of MIDI sources into canonical.db.

``load_paths`` drives the whole phase: it mints ONE load derivation stamp, then loads
every path in sorted order (deterministic ids, S8.10) inside a single transaction per
file. It writes GIVEN columns and junk marks, and nothing else -- no metre defaulting,
no tempo averaging, no dropping, no quantisation, no line inference (S8, "what the
loader must NOT do"). ``ran_at`` and ``imported`` are injected by the caller: no clock
is read below the runner (A008; the byte-identical re-load gate covers every table).
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.midi_load.load_writer import write_source
from corpus.tools.canonical.midi_load.source_reader import read_source

LOAD_PASS = "load"
LOAD_VERSION = "1.0.0"


def load_file(conn: sqlite3.Connection, *, path: str, derivation: int,
              imported: str) -> int:
    """Load ONE source file; returns its tSource id."""
    parse = read_source(path=path)
    return write_source(conn, parse=parse, derivation=derivation, imported=imported)


def load_paths(conn: sqlite3.Connection, *, paths: tuple[str, ...], ran_at: str) -> int:
    """Load every path (sorted, each committed); returns the load derivation id."""
    assert paths, (
        "load_paths got an empty path list -- point the build at the source "
        "directory's .mid files."
    )
    derivation = mint_derivation(conn, pass_name=LOAD_PASS, version=LOAD_VERSION,
                                 ran_at=ran_at)
    conn.commit()
    for path in sorted(paths):
        load_file(conn, path=path, derivation=derivation, imported=ran_at)
        conn.commit()
    return derivation
