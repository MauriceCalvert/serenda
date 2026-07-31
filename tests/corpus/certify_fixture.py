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
from corpus.tools.canonical import canonical_views
from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.canonical_decorate import decorate_all
from corpus.tools.canonical.canonical_interpret import interpret_all
from corpus.tools.canonical.canonical_schema import DDL
from corpus.tools.canonical.midi_load.load_source import load_file

RUN_DATE = "2026-07-30"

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
                stripped: bool = False,
                work_key: str | None = None) -> tuple[sqlite3.Connection, str, str]:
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
    _populate(conn, derivation=derivation, work_key=work_key)
    conn.commit()
    return conn, db_path, sources


# Two streams a tenth apart, four quarter notes each, 4/4 -- enough that EVERY decoration
# table but tSequenceCand is populated: the pair-wise tables need two simultaneous streams
# and a figure window needs four notes in one. A fixture that left a table empty could not
# host a reject for it.
_DECO_TRACKS = [
    [mido.MetaMessage("time_signature", numerator=4, denominator=4),
     on(60), off(60, t=480), on(62), off(62, t=480),
     on(64), off(64, t=480), on(65), off(65, t=480)],
    [on(48, ch=1), off(48, t=480, ch=1), on(50, ch=1), off(50, t=480, ch=1),
     on(52, ch=1), off(52, t=480, ch=1), on(53, ch=1), off(53, t=480, ch=1)],
]


def _melody(pitches, *, ch: int) -> list:
    """One quarter note per pitch, back to back at ppq 480."""
    out: list = []
    for pitch in pitches:
        out += [on(pitch, ch=ch), off(pitch, t=480, ch=ch)]
    return out


# Three bars of 4/4 in C major, two streams, closing V->I with the tonic on top: enough for
# EVERY Tier-2 layer to fire. 12 notes per stream give the 5-interval head the thematic pass
# needs and the 4-note windows the cell pass needs, the bars give the bar-keyed layers something
# to key on, and the final bass G->C under a soprano C is a textbook PAC -- so a fixture where
# the cadence layer produced nothing could not be mistaken for one where it worked.
_T2_TRACKS = [
    [mido.MetaMessage("time_signature", numerator=4, denominator=4)]
    + _melody([60, 62, 64, 65, 67, 65, 64, 62, 60, 64, 62, 60], ch=0),
    _melody([48, 48, 52, 53, 55, 55, 52, 50, 48, 55, 55, 48], ch=1),
]


def build_interpreted(tmp_path, *, work_key: str | None = "C major"
                      ) -> tuple[sqlite3.Connection, str, str]:
    """A valid corpus carrying both the phase-8 decoration and the phase-9 Tier-2 layers."""
    conn, db_path, sources = build_valid(tmp_path, tracks=_T2_TRACKS, work_key=work_key)
    canonical_views.ensure_vmovement(conn)
    decorate_all(conn, ran_at=RAN_AT)
    interpret_all(conn, run_date=RUN_DATE)
    conn.commit()
    return conn, db_path, sources


def build_decorated(tmp_path, *, work_key: str | None = "G major"
                    ) -> tuple[sqlite3.Connection, str, str]:
    """A valid corpus carrying the phase-8 decoration layer.

    `vMovement` is created here because decoration reads its movement roster and catalogue
    key through it -- `build_valid` alone stops at the tables, which is the state an
    undecorated corpus is legitimately in.
    """
    conn, db_path, sources = build_valid(tmp_path, tracks=_DECO_TRACKS,
                                         work_key=work_key)
    canonical_views.ensure_vmovement(conn)
    decorate_all(conn, ran_at=RAN_AT)
    conn.commit()
    return conn, db_path, sources


def _plain_db(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.executescript(DDL)
    return conn


def _populate(conn: sqlite3.Connection, *, derivation: int,
              work_key: str | None = None) -> None:
    from corpus.tools.canonical.canonical_quantise import quantise_all
    from corpus.tools.canonical.encoding_quality import measure_quality
    conn.execute("INSERT INTO tWork (catalog, catalog_number, variant, title, work_key) "
                 "VALUES ('BWV', '846', '', 'Prelude', ?)", (work_key,))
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
    # tracks and channels are both RECOUNTED by invariant 12, so the fixture must state the
    # true values rather than placeholders -- a valid corpus is one certify accepts. (tracks
    # was hardcoded to 1, which held only while every fixture was single-track.)
    tracks, channels = conn.execute(
        "SELECT COUNT(DISTINCT track), COUNT(DISTINCT channel) FROM tNote").fetchone()
    conn.execute(
        "INSERT INTO tEncoding (movement, source, tick_lo, tick_hi, tracks, channels, "
        "notes) VALUES (1, 1, 0, ?, ?, ?, ?)", (hi, tracks, channels, notes))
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
