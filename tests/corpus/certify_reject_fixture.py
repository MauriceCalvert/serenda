"""The reject-corpus harness for `canonical_certify_test` (not collected: no _test suffix).

Split out under M008 (#0210) along the seam the finding names: the shared harness that
BUILDS a breakable corpus, apart from the one-fixture-per-invariant checks that use it.
That is a real seam -- these three are the only statements in the battery that are not an
invariant -- and it leaves each check reading as what it is.

The corpus is deliberately CONSTRAINT-STRIPPED (`schema_fixture.stripped_ddl`): several
invariants restate something the schema also enforces, and the gate must catch them even
where the belt normally holds, because a real corruption arrives by a path that never met
the constraint -- a hand-edited DB, a partial restore, a schema migration.
"""
from __future__ import annotations

import os
import sqlite3

import mido
import yaml

from canonical_fixture import RAN_AT, make_file, off, on
from certify_fixture import catalogue_path, played_roots
from schema_fixture import stripped_ddl
from corpus.tools.canonical import canonical_views
from corpus.tools.canonical.canonical_certify import certify
from corpus.tools.canonical.canonical_inputs import digest_of, stamp_inputs
from corpus.tools.canonical.canonical_schema import seed_genres


def _corpus(tmp_path) -> tuple[str, str, str]:
    """A minimal, GREEN corpus on disk. Returns (db, sources_dir, exclusions).

    Two tracks on ONE channel, which is two actuators under E6 -- the case a
    channel-only rule would collapse, so inv 3's re-read has something to disagree with.
    """
    path = make_file(str(tmp_path / "bwv0781.mid"),
                     tracks=[[on(60), off(60, t=480)], [on(48), off(48, t=480)]])
    db_path = str(tmp_path / "c.db")
    conn = sqlite3.connect(db_path)
    conn.executescript(stripped_ddl())
    # tGenre is a REFERENCE table seeded by `create_schema`, so a GREEN corpus has it: an
    # unseeded one fails invariant 16 on every genre at once and buries the single reject
    # each fixture below is actually testing.
    seed_genres(conn)
    conn.execute("INSERT INTO tComposer (ID, name) VALUES (1, 'J. S. Bach')")
    conn.execute("INSERT INTO tCatalog (catalog, composer) VALUES ('BWV', 1)")
    conn.execute("INSERT INTO tWork (ID, catalog, catalog_number, title, section) "
                 "VALUES (1, 'BWV', '781', 'Invention', 'keyboard')")
    conn.execute("INSERT INTO tDerivation (ID, pass, version, ran_at) "
                 "VALUES (1, 'load', 'test', ?)", (RAN_AT,))
    # The file's REAL digest, not a 64-zero placeholder: invariant 11 declares the length,
    # invariant 17 (#0473) compares the VALUE against the source on disk, and a fixture
    # that calls itself green has to be a corpus the gate can actually certify.
    conn.execute("INSERT INTO tFile (ID, path, work, source, sha256, ppq, midi_format, "
                 "imported, derivation) VALUES (1, ?, 1, 'bwv', ?, 480, 1, ?, 1)",
                 (path, digest_of(path), RAN_AT))
    # The input fingerprint, after the hand-written tDerivation row so this one takes its
    # own id: invariant 17 reads it, and a corpus without it is one that cannot say what
    # it was built from.
    stamp_inputs(conn, ran_at=RAN_AT)
    conn.execute("INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
                 "title_authority, genre, time_num, time_den, metre_authority, "
                 "key_authority, preferred, preference_reason, derivation) VALUES "
                 "(1, 1, 1, 'single', '', 'none', '', 4, 4, 'midi', 'none', 1, "
                 "'only_file', 1)")
    for actuator in (1, 2):
        conn.execute("INSERT INTO tActuator (ID, movement, ordinal, derivation) "
                     "VALUES (?, 1, ?, 1)", (actuator, actuator))
        # Stamped as quantised, so the derived columns must be FILLED: rawOffset/Offset/
        # durationDoubt are licensed NULL only before phase 4 has run, and this corpus
        # says it has.
        conn.execute("INSERT INTO tNote (ID, actuator, midiNote, velocity, onset_tick, "
                     "release_tick, rawOffset, Offset, Duration, bar, beat, "
                     "durationDoubt, quantise_stamp, derivation) VALUES "
                     "(?, ?, 60, 64, 0, 480, 0.0, 0.0, 0.25, 1, 1.0, 0, 1, 1)",
                     (actuator, actuator))
    canonical_views.ensure_vmovement(conn)
    conn.commit()
    conn.close()
    exclusions = str(tmp_path / "ex.yaml")
    with open(exclusions, "w", encoding="utf-8") as handle:
        yaml.safe_dump({"exclusions": []}, handle)
    return db_path, str(tmp_path), exclusions


def _run(tmp_path, *statements: str):
    db_path, sources, exclusions = _corpus(tmp_path)
    conn = sqlite3.connect(db_path)
    for statement in statements:
        conn.execute(statement)
    conn.commit()
    conn.close()
    return certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                   exclusions_path=exclusions,
                   catalogue_path=catalogue_path(tmp_path))


def _broken(result, invariant: int) -> bool:
    return any(v.invariant == invariant for v in result.violations)
