"""Schema for gestures/corpus/canonical.db -- canonical_corpus_spec.md S7, verbatim.

The DDL is the spec's, transcribed with three additive hardenings (each a tighter
constraint, never a changed meaning): STRICT tables, a CHECK on the
tMovement.boundary_authority roster, and indices for the build's join paths.
canonical.db must NEVER expose a view named vPiece (spec S12: the name is poisoned so
stale legacy readers fail loudly); vMovement is created by the build (S13), not here.

There is NO tVoice table and no tNote.voice column -- excised 2026-07-29 (operator
ruling; spec S4). The corpus records ACTUATORS (tTrack) and the notes they produce;
a voice is an inference the corpus does not make. The read unit is the STREAM, the
(track, channel) pair, which is GIVEN and needs no column of its own. A separator was
built, measured against every axis it was meant to unblock, degraded all of them, and
was written off (finding 0209) -- so an empty socket would only invite a reader to
filter on "proper lines", which is measurably worse than reading the whole stream.
"""
from __future__ import annotations

import sqlite3

DDL = """
CREATE TABLE tWork (
    ID             INTEGER PRIMARY KEY,
    catalog        TEXT    NOT NULL,
    catalog_number TEXT    NOT NULL,
    variant        TEXT    NOT NULL DEFAULT '',
    title          TEXT    NOT NULL,
    work_key       TEXT,
    scoring        TEXT,
    composed       TEXT,
    catalog_row    INTEGER,
    UNIQUE (catalog, catalog_number, variant)
) STRICT;

CREATE TABLE tDerivation (
    ID      INTEGER PRIMARY KEY,
    pass    TEXT NOT NULL,
    version TEXT NOT NULL,
    ran_at  TEXT NOT NULL,
    UNIQUE (pass, version)
) STRICT;

CREATE TABLE tMovement (
    ID                  INTEGER PRIMARY KEY,
    work                INTEGER NOT NULL REFERENCES tWork(ID),
    ordinal             INTEGER NOT NULL,
    title               TEXT    NOT NULL DEFAULT '',
    boundary_authority  TEXT    NOT NULL,
    boundary_confidence REAL    NOT NULL,
    derivation          INTEGER NOT NULL REFERENCES tDerivation(ID),
    CHECK (boundary_authority IN ('filename', 'midi_marker', 'catalogue', 'operator')),
    CHECK (ordinal >= 1),
    UNIQUE (work, ordinal)
) STRICT;

CREATE TABLE tSource (
    ID          INTEGER PRIMARY KEY,
    path        TEXT    NOT NULL UNIQUE,
    sha256      TEXT    NOT NULL,
    ppq         INTEGER NOT NULL,
    midi_format INTEGER NOT NULL,
    imported    TEXT    NOT NULL
) STRICT;

CREATE TABLE tTrack (
    ID          INTEGER PRIMARY KEY,
    source      INTEGER NOT NULL REFERENCES tSource(ID),
    number      INTEGER NOT NULL,
    name        TEXT    NOT NULL DEFAULT '',
    junk_reason TEXT,
    derivation  INTEGER NOT NULL REFERENCES tDerivation(ID),
    UNIQUE (source, number)
) STRICT;

CREATE TABLE tEncoding (
    ID                  INTEGER PRIMARY KEY,
    movement            INTEGER NOT NULL REFERENCES tMovement(ID),
    source              INTEGER NOT NULL REFERENCES tSource(ID),
    tick_lo             INTEGER NOT NULL,
    tick_hi             INTEGER NOT NULL,
    tracks              INTEGER NOT NULL,
    notes               INTEGER NOT NULL,
    junk_notes          INTEGER,
    is_junk             INTEGER NOT NULL DEFAULT 0,
    onsets_displaced    INTEGER,
    duration_doubt      INTEGER,
    grid_class          TEXT,
    gate_constant       INTEGER,
    tempo_events        INTEGER,
    onset_dispersion    REAL,
    metre_reliable      INTEGER,
    nonbinary_durations INTEGER,
    quality_stamp       INTEGER REFERENCES tDerivation(ID),
    is_canonical        INTEGER NOT NULL DEFAULT 0,
    canonical_reason    TEXT,
    canonical_stamp     INTEGER REFERENCES tDerivation(ID),
    UNIQUE (movement, source, tick_lo),
    CHECK (is_canonical = 0 OR canonical_reason IS NOT NULL)
) STRICT;

CREATE TABLE tNote (
    ID             INTEGER PRIMARY KEY,
    track          INTEGER NOT NULL REFERENCES tTrack(ID),
    midiNote       INTEGER NOT NULL,
    channel        INTEGER NOT NULL,
    velocity       INTEGER NOT NULL,
    onset_tick     INTEGER NOT NULL,
    release_tick   INTEGER NOT NULL,
    rawOffset      REAL,
    Offset         REAL,
    Duration       REAL,
    bar            INTEGER,
    beat           REAL,
    durationDoubt  INTEGER,
    junk_reason    TEXT,
    release_doubt  TEXT,
    derivation     INTEGER NOT NULL REFERENCES tDerivation(ID),
    quantise_stamp INTEGER REFERENCES tDerivation(ID),
    CHECK (junk_reason IS NULL OR release_doubt IS NULL)
) STRICT;

CREATE TABLE tTimeSignature (
    track   INTEGER NOT NULL REFERENCES tTrack(ID),
    seq     INTEGER NOT NULL,
    at_tick INTEGER NOT NULL,
    num     INTEGER NOT NULL,
    den     INTEGER NOT NULL,
    PRIMARY KEY (track, seq)
) STRICT;

CREATE TABLE tTempo (
    track            INTEGER NOT NULL REFERENCES tTrack(ID),
    seq              INTEGER NOT NULL,
    at_tick          INTEGER NOT NULL,
    usec_per_quarter INTEGER NOT NULL,
    PRIMARY KEY (track, seq)
) STRICT;

CREATE TABLE tKeySignature (
    track   INTEGER NOT NULL REFERENCES tTrack(ID),
    seq     INTEGER NOT NULL,
    at_tick INTEGER NOT NULL,
    key     TEXT    NOT NULL,
    PRIMARY KEY (track, seq)
) STRICT;

CREATE TABLE tEvent (
    track   INTEGER NOT NULL REFERENCES tTrack(ID),
    seq     INTEGER NOT NULL,
    at_tick INTEGER NOT NULL,
    kind    TEXT    NOT NULL,
    channel INTEGER,
    num     INTEGER,
    num2    INTEGER,
    text    TEXT,
    PRIMARY KEY (track, seq)
) STRICT;

CREATE INDEX iTrack_source ON tTrack (source);
CREATE INDEX iEncoding_movement ON tEncoding (movement);
CREATE INDEX iEncoding_source ON tEncoding (source);
CREATE INDEX iMovement_work ON tMovement (work);
CREATE INDEX iNote_track_onset ON tNote (track, onset_tick);
"""


def create_schema(conn: sqlite3.Connection) -> None:
    """Create every S7 table in an EMPTY database; throws if any table already exists."""
    existing = conn.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table', 'view')").fetchall()
    assert not existing, (
        f"create_schema needs an empty database, found {sorted(r[0] for r in existing)}: "
        f"the canonical corpus is built from scratch, never over an existing DB -- "
        f"delete the target (and its -wal/-shm sidecars) and re-run the build."
    )
    conn.executescript(DDL)
