"""Helpers for the certify battery (not collected: no _test suffix).

Some invariants restate a constraint the SCHEMA already enforces -- a duplicate
ordinal, a canonical row with a NULL reason. Spec S11 requires those rejects to be
built against a CONSTRAINT-STRIPPED database: the gate must catch them even where the
belt normally holds, because a real corruption arrives through a path that never met
the constraint (a hand-edited DB, a partial restore, a schema migration).
"""
from __future__ import annotations

import os
import re
import sqlite3

import mido

from canonical_fixture import RAN_AT, make_file, off, on
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.canonical_schema import DDL
from corpus.tools.canonical.midi_load.load_source import load_file

# Drop UNIQUE/CHECK table constraints (whole lines), then repair the comma the
# removal leaves dangling before the closing paren.
_CONSTRAINT_LINE = re.compile(r"^\s*(UNIQUE|CHECK)\s*\(.*$", re.MULTILINE)
_DANGLING = re.compile(r",(\s*\n\s*\)\s*STRICT;)")


def stripped_ddl() -> str:
    """The real DDL with its table-level UNIQUE/CHECK constraints removed."""
    without = _CONSTRAINT_LINE.sub("", DDL)
    repaired = _DANGLING.sub(r"\1", without)
    assert "CHECK (" not in repaired and "UNIQUE (" not in repaired, (
        "the constraint stripper missed something -- the reject fixtures would then "
        "be blocked by the belt instead of testing the gate")
    return repaired


def stripped_db(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(stripped_ddl())
    return conn


def build_valid(tmp_path, *, name: str = "src.mid", tracks=None,
                stripped: bool = False) -> tuple[sqlite3.Connection, str, str]:
    """A minimal VALID corpus: one source, one work, one movement, one canonical
    encoding. Returns (conn, db_path, sources_dir)."""
    sources = str(tmp_path / "sources")
    os.makedirs(sources, exist_ok=True)
    path = make_file(os.path.join(sources, name), tracks=tracks or [[
        mido.MetaMessage("time_signature", numerator=4, denominator=4),
        on(60), off(60, t=480), on(62), off(62, t=480)]])
    db_path = str(tmp_path / "canonical.db")
    conn = stripped_db(db_path) if stripped else _plain_db(db_path)
    derivation = mint_derivation(conn, pass_name="load", version="test",
                                 ran_at=RAN_AT)
    load_file(conn, path=path, derivation=derivation, imported=RAN_AT)
    _populate(conn, derivation=derivation)
    conn.commit()
    return conn, db_path, sources


def _plain_db(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(DDL)
    return conn


def _populate(conn: sqlite3.Connection, *, derivation: int) -> None:
    from corpus.tools.canonical.canonical_quantise import quantise_all
    from corpus.tools.canonical.encoding_quality import measure_quality
    conn.execute("INSERT INTO tWork (catalog, catalog_number, variant, title) "
                 "VALUES ('BWV', '846', '', 'Prelude')")
    # The movement carries the SEGMENT pass's stamp, not the load stamp: that stamp is
    # what vouches for the windows beneath it (ruling D11, certify_agreement).
    segment_stamp = mint_derivation(conn, pass_name="movement_segment",
                                    version="test", ran_at=RAN_AT)
    conn.execute(
        "INSERT INTO tMovement (work, ordinal, title, boundary_authority, "
        "boundary_confidence, derivation) VALUES (1, 1, '', 'filename', 0.95, ?)",
        (segment_stamp,))
    hi = conn.execute("SELECT MAX(release_tick) + 1 FROM tNote").fetchone()[0]
    notes = conn.execute("SELECT COUNT(*) FROM tNote").fetchone()[0]
    # channels is RECOUNTED by invariant 12, so the fixture must state the true value
    # rather than a placeholder -- a valid corpus is one certify accepts.
    channels = conn.execute("SELECT COUNT(DISTINCT channel) FROM tNote").fetchone()[0]
    conn.execute(
        "INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, channels, "
        "notes) VALUES (1, 1, 0, ?, 1, ?, ?)", (hi, channels, notes))
    quantise_all(conn, ran_at=RAN_AT)
    measure_quality(conn, ran_at=RAN_AT)
    select_stamp = mint_derivation(conn, pass_name="select", version="test",
                                   ran_at=RAN_AT)
    conn.execute("UPDATE tEncoding SET is_canonical = 1, canonical_reason = "
                 "'only_encoding', canonical_stamp = ?", (select_stamp,))


def empty_exclusions(tmp_path) -> str:
    path = str(tmp_path / "exclusions.yaml")
    with open(path, "w", encoding="ascii") as handle:
        handle.write("exclusions: []\n")
    return path
