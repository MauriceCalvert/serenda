"""Schema for corpus/canonical.db -- canonical_entity_model.md section 2.

Seven entities on one chain, and each arrow is a foreign key:

    tNote -> tActuator -> tMovement -> tFile -> tWork -> tCatalog -> tComposer

A note reaches its file by exactly one path, so "a note belongs to a single movement"
is structural rather than asserted (E3), and a movement belongs to its FILE (E2): two
files that encode the Allemande of BWV 807 hold two movements, each its own row,
neither deleted and neither fused. Which of them a consumer should read is
`tMovement.preferred`, and the set they compete in is the query
(tFile.work, tMovement.ordinal) -- ordinal being the movement's position in the WORK.

MIDI transport coordinates are elided at load and never stored (E5): `(track, channel)`
determines actuator identity and is then dropped, a GM program determines an instrument
and is then dropped. `onset_tick` is NOT in that category and stays -- track and channel
are how the file was packed, while a tick IS the timing, the given datum the corpus
orders by.

Optional facts are RELATIONS, not nullable columns (standing operator ruling). A row
exists only when the fact does, so the key carries the meaning and NULL is never asked
to:

  tFileReject         -- a file the loader refused, and which rule refused it. Keyed by
                         PATH, because a refused file has no tFile row to key on.
  tActuatorInstrument -- "no instrument was assigned" stays distinguishable from
                         "assigned instrument 0".
  tMovementMetre      -- a metre CHANGE inside a movement. The metre in force at the
                         start is on tMovement itself.
  tNoteJunk           -- a note that should not sound.
  tNoteReleaseDoubt   -- a real note whose GATE is unreliable.
  tScoreMeasure       -- a DCML score source's written measures and repeat map
  tScoreChord            (dcml_programme.md S2): GIVEN facts of the file, as its notes are,
  tScoreMark             stored by `score_annotation_load` and transcribed into Tier 2 by
                         `interpret_score_labels`. A file outside the DCML family has none.

The last two were 99.89% and 99.54% NULL as columns. Their old companion CHECK
(never both) cannot be a CHECK across two tables, so certify gates it; every other
cross-table rule in this corpus is already gated the same way.

canonical.db must NEVER expose a view named vPiece: the name is poisoned so a stale
legacy reader fails loudly rather than misjoining ids. The views are created by
canonical_views, not here.

There is no tVoice table and no tNote.voice column. The corpus records ACTUATORS and
the notes they produce; a voice is an inference the corpus does not make.

tBuildInput is the corpus's record of what the build READ, as tDerivation is its record of
what CODE read it (#0473). One row per catalogue, rule YAML or committed manifest, keyed by
basename, holding that file's sha256 at build time -- of its text as git stores it, every CRLF
read as LF (`canonical_inputs.text_digest_of`), so a checkout's line endings cannot move it. The source roster is NOT in it -- tFile.sha256 and
tFileReject.sha256 already hold it file by file, and `canonical_inputs` compares those.

tGenre is the one table on no arrow of the chain: a REFERENCE table, seeded from
genre_vocabulary.yaml by create_schema before anything else is written. It exists so the
genre columns can be gated against a declared vocabulary instead of holding whatever a
writer happened to put there -- which is what they did until 2026-08-03, when
certify_fields declared tMovement.genre with no domain at all.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.canonical_constants import (
    FILE_REJECTS, FILE_SOURCES, KEY_AUTHORITIES, METRE_AUTHORITIES,
    ORDINAL_AUTHORITIES, PREFERENCE_REASONS, TITLE_AUTHORITIES)
from corpus.tools.canonical.genre_vocabulary import VOCABULARY


def _roster(values: tuple[str, ...]) -> str:
    """A CHECK IN (...) list rendered from the one Python definition, so the DDL and the
    writers can never drift apart (A007)."""
    return ", ".join(f"'{value}'" for value in values)


DDL = f"""
CREATE TABLE tComposer (
    ID   INTEGER PRIMARY KEY,
    name TEXT    NOT NULL UNIQUE
) STRICT;

CREATE TABLE tCatalog (
    catalog  TEXT    PRIMARY KEY,
    composer INTEGER NOT NULL REFERENCES tComposer(ID)
) STRICT;

-- The genre VOCABULARY, seeded from genre_vocabulary.yaml (the one home) before any work
-- is written. A reference table rather than a CHECK roster like FILE_SOURCES, because it is
-- read at ANALYSIS time too: `--genre` addresses `vMovement.genre`, and a consumer must be
-- able to ask what the legal values are without importing the build package.
--
-- `container = 1` names an ordered ASSEMBLY of movements -- sonata, suite, variation -- and
-- is legal on tWork.genre only. `vocabulary.md` 3 makes a genre a correlated signature
-- across the axes; a sonata's movements run slow-fast-slow-fast and span the space rather
-- than occupying a point in it, so 'sonata' is not one movement's form. This is why `sonata`
-- sits on 38 works and 0 movements, and why writing it onto the Adagio BWV 968 would have
-- claimed a movement's form is 'sonata'.
--
-- No FOREIGN KEY from tWork.genre or tMovement.genre. Both are NOT NULL DEFAULT '' and '' is
-- the WITHHELD marker (318 movements of the BWV slice state no genre), and tWork.genre also
-- legally holds compounds -- 'prelude-and-fugue' names two atomic genres and is gated
-- part-by-part. Neither shape is expressible as an FK, so certify gates them, exactly as the
-- schema docstring says every cross-table rule in this corpus is gated.
CREATE TABLE tGenre (
    genre     TEXT    PRIMARY KEY,
    container INTEGER NOT NULL,
    CHECK (genre <> ''),
    CHECK (container IN (0, 1))
) STRICT;

CREATE TABLE tWork (
    ID             INTEGER PRIMARY KEY,
    catalog        TEXT    NOT NULL REFERENCES tCatalog(catalog),
    catalog_number TEXT    NOT NULL,
    title          TEXT    NOT NULL DEFAULT '',
    section        TEXT    NOT NULL DEFAULT '',
    genre          TEXT    NOT NULL DEFAULT '',
    work_key       TEXT,
    scoring        TEXT,
    composed       TEXT,
    UNIQUE (catalog, catalog_number)
) STRICT;

CREATE TABLE tDerivation (
    ID      INTEGER PRIMARY KEY,
    pass    TEXT NOT NULL,
    version TEXT NOT NULL,
    ran_at  TEXT NOT NULL,
    UNIQUE (pass, version)
) STRICT;

-- What the build READ, beside what CODE read it (#0473). A tDerivation row names a pass
-- and its version; nothing named the inputs, so a catalogue or rule-YAML edit left the
-- smart build reading CURRENT and certify green. One row per such file, keyed by its
-- basename. The source ROSTER is deliberately absent: tFile.sha256 and tFileReject.sha256
-- already record it file by file, and a second copy would be a second source of truth.
CREATE TABLE tBuildInput (
    name       TEXT    PRIMARY KEY,
    sha256     TEXT    NOT NULL,
    derivation INTEGER NOT NULL REFERENCES tDerivation(ID),
    CHECK (name <> ''),
    CHECK (LENGTH(sha256) = 64)
) STRICT;

CREATE TABLE tFile (
    ID          INTEGER PRIMARY KEY,
    path        TEXT    NOT NULL UNIQUE,
    work        INTEGER NOT NULL REFERENCES tWork(ID),
    source      TEXT    NOT NULL,
    sha256      TEXT    NOT NULL,
    ppq         INTEGER NOT NULL,
    midi_format INTEGER NOT NULL,
    imported    TEXT    NOT NULL,
    derivation  INTEGER NOT NULL REFERENCES tDerivation(ID),
    CHECK (source IN ({_roster(FILE_SOURCES)}))
) STRICT;

CREATE TABLE tFileReject (
    path   TEXT    PRIMARY KEY,
    sha256 TEXT    NOT NULL,
    kind   TEXT    NOT NULL,
    detail TEXT    NOT NULL,
    stamp  INTEGER NOT NULL REFERENCES tDerivation(ID),
    CHECK (kind IN ({_roster(FILE_REJECTS)})),
    CHECK (detail <> '')
) STRICT;

CREATE TABLE tMovement (
    ID                INTEGER PRIMARY KEY,
    file              INTEGER NOT NULL REFERENCES tFile(ID),
    ordinal           INTEGER NOT NULL,
    ordinal_authority TEXT    NOT NULL,
    title             TEXT    NOT NULL DEFAULT '',
    title_authority   TEXT    NOT NULL,
    genre             TEXT    NOT NULL DEFAULT '',
    time_num          INTEGER,
    time_den          INTEGER,
    metre_authority   TEXT    NOT NULL,
    -- The movement's NOTATED start in FILE ticks: the bar line at or before its
    -- window, not its first sounding note (#0225). Stored because it cannot be
    -- recovered afterwards -- the window boundary and the anacrusis markers are both
    -- gone by then -- and quantise anchors bar/beat on it.
    origin_tick       INTEGER NOT NULL DEFAULT 0,
    -- The MIDI key-signature byte, verbatim. A SIGNATURE, not a key: it cannot tell
    -- E-flat major from C minor, and its absence reads as C, so 40% of it contradicted
    -- the catalogue. Read `key` instead (#0241); this stays because it is what the
    -- file said.
    key_sig           TEXT,
    -- The movement's KEY: catalogue first, MIDI second, `key_authority` naming which --
    -- the contract `metre_authority` already gives the metre (#0241). A key and its
    -- authority are ONE fact, so the CHECK below ties them: 'none' means nothing is
    -- known and the key is NULL, and every other authority names a source that spoke.
    key               TEXT,
    key_authority     TEXT    NOT NULL,
    preferred         INTEGER NOT NULL DEFAULT 0,
    preference_reason TEXT,
    derivation        INTEGER NOT NULL REFERENCES tDerivation(ID),
    CHECK (ordinal >= 1),
    CHECK (ordinal_authority IN ({_roster(ORDINAL_AUTHORITIES)})),
    CHECK (title_authority   IN ({_roster(TITLE_AUTHORITIES)})),
    CHECK (metre_authority   IN ({_roster(METRE_AUTHORITIES)})),
    CHECK (key_authority     IN ({_roster(KEY_AUTHORITIES)})),
    CHECK ((key IS NULL) = (key_authority = 'none')),
    CHECK (preferred IN (0, 1)),
    CHECK (preferred = 0 OR preference_reason IS NOT NULL),
    CHECK (preference_reason IS NULL OR preference_reason IN ({_roster(PREFERENCE_REASONS)})),
    CHECK ((time_num IS NULL) = (time_den IS NULL)),
    CHECK (time_num IS NULL OR time_num > 1),
    CHECK (origin_tick >= 0),
    UNIQUE (file, ordinal)
) STRICT;

CREATE TABLE tMovementMetre (
    movement INTEGER NOT NULL REFERENCES tMovement(ID),
    at_tick  INTEGER NOT NULL,
    num      INTEGER NOT NULL,
    den      INTEGER NOT NULL,
    PRIMARY KEY (movement, at_tick),
    CHECK (num > 1)
) STRICT;

CREATE TABLE tActuator (
    ID         INTEGER PRIMARY KEY,
    movement   INTEGER NOT NULL REFERENCES tMovement(ID),
    ordinal    INTEGER NOT NULL,
    derivation INTEGER NOT NULL REFERENCES tDerivation(ID),
    CHECK (ordinal >= 1),
    UNIQUE (movement, ordinal)
) STRICT;

CREATE TABLE tInstrument (
    ID   INTEGER PRIMARY KEY,
    name TEXT    NOT NULL UNIQUE
) STRICT;

CREATE TABLE tActuatorInstrument (
    actuator   INTEGER PRIMARY KEY REFERENCES tActuator(ID),
    instrument INTEGER NOT NULL REFERENCES tInstrument(ID)
) STRICT;

CREATE TABLE tNote (
    ID             INTEGER PRIMARY KEY,
    actuator       INTEGER NOT NULL REFERENCES tActuator(ID),
    midiNote       INTEGER NOT NULL,
    velocity       INTEGER NOT NULL,
    onset_tick     INTEGER NOT NULL,
    release_tick   INTEGER NOT NULL,
    rawOffset      REAL,
    Offset         REAL,
    Duration       REAL,
    bar            INTEGER,
    beat           REAL,
    durationDoubt  INTEGER,
    derivation     INTEGER NOT NULL REFERENCES tDerivation(ID),
    quantise_stamp INTEGER REFERENCES tDerivation(ID)
) STRICT;

CREATE TABLE tNoteJunk (
    note   INTEGER PRIMARY KEY REFERENCES tNote(ID),
    reason TEXT    NOT NULL,
    CHECK (reason <> '')
) STRICT;

CREATE TABLE tNoteReleaseDoubt (
    note  INTEGER PRIMARY KEY REFERENCES tNote(ID),
    doubt TEXT    NOT NULL,
    CHECK (doubt <> '')
) STRICT;

CREATE TABLE tScoreMeasure (
    movement INTEGER NOT NULL REFERENCES tMovement(ID),
    part     INTEGER NOT NULL,
    mc       INTEGER NOT NULL,
    at_tick  INTEGER NOT NULL,
    next     TEXT    NOT NULL,
    PRIMARY KEY (movement, part, mc),
    CHECK (part >= 1 AND mc >= 1 AND next <> '')
) STRICT;

CREATE TABLE tScoreChord (
    movement   INTEGER NOT NULL REFERENCES tMovement(ID),
    at_tick    INTEGER NOT NULL,
    seq        INTEGER NOT NULL,
    key_pc     INTEGER NOT NULL,
    key_minor  INTEGER NOT NULL,
    root_pc    INTEGER NOT NULL,
    bass_pc    INTEGER NOT NULL,
    chord_type TEXT    NOT NULL,
    label      TEXT    NOT NULL,
    PRIMARY KEY (movement, at_tick, seq),
    CHECK (key_pc BETWEEN 0 AND 11 AND key_minor IN (0, 1)),
    CHECK (root_pc BETWEEN 0 AND 11 AND bass_pc BETWEEN 0 AND 11)
) STRICT;

CREATE TABLE tScoreMark (
    movement  INTEGER NOT NULL REFERENCES tMovement(ID),
    at_tick   INTEGER NOT NULL,
    seq       INTEGER NOT NULL,
    kind      TEXT    NOT NULL,
    value     TEXT    NOT NULL,
    key_pc    INTEGER NOT NULL,
    key_minor INTEGER NOT NULL,
    label     TEXT    NOT NULL,
    PRIMARY KEY (movement, at_tick, seq, kind),
    CHECK (kind IN ('cadence', 'phrase') AND value <> ''),
    CHECK (key_pc BETWEEN 0 AND 11 AND key_minor IN (0, 1))
) STRICT;

CREATE INDEX iWork_catalog      ON tWork      (catalog);
CREATE INDEX iFile_work         ON tFile      (work);
CREATE INDEX iMovement_file     ON tMovement  (file);
CREATE INDEX iMovement_pref     ON tMovement  (preferred);
CREATE INDEX iActuator_movement ON tActuator  (movement);
CREATE INDEX iNote_actuator     ON tNote      (actuator, onset_tick);
"""


def create_schema(conn: sqlite3.Connection) -> None:
    """Create every table in an EMPTY database and seed tGenre; throws if a table exists."""
    existing = conn.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table', 'view')").fetchall()
    assert not existing, (
        f"create_schema needs an empty database, found {sorted(r[0] for r in existing)}: "
        f"the canonical corpus is built from scratch, never over an existing DB -- "
        f"delete the target (and its -wal/-shm sidecars) and re-run the build."
    )
    conn.executescript(DDL)
    seed_genres(conn)


def seed_genres(conn: sqlite3.Connection) -> None:
    """Write the genre vocabulary into tGenre.

    Part of schema creation rather than its own build phase: tGenre is a REFERENCE table, so
    an empty one is not a corpus at an earlier stage but a corpus whose genre gates cannot
    fire. Seeding it here means no phase can forget to, and the load pass -- the first writer
    of tWork.genre -- already finds the vocabulary in place.
    """
    conn.executemany(
        "INSERT INTO tGenre (genre, container) VALUES (?, ?)",
        [(genre, int(genre in VOCABULARY.containers)) for genre in VOCABULARY.genres])
