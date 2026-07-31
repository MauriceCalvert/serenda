"""The certify gate, and one fixture per invariant that it must REJECT.

A validator that has never failed proves nothing (E008), so every invariant here is
shown failing on a corpus built to break it, not merely passing on a good one.

The rejects are built against a CONSTRAINT-STRIPPED database (`certify_fixture`). Some
invariants restate something the schema also enforces -- a numerator-1 metre, a
preference reason on an unpreferred movement -- and the gate must catch them even where
the belt normally holds, because a real corruption arrives through a path that never met
the constraint: a hand-edited DB, a partial restore, a schema migration.

This replaces the battery written for the old shape. Half of that one checked failures
the entity chain now makes structurally impossible -- a note in two windows, a note in
none, an encoding whose movement belongs to another work -- and a check that cannot fail
is not coverage.
"""
from __future__ import annotations

import os
import sqlite3

import mido
import yaml

from canonical_fixture import RAN_AT, make_file, off, on
from schema_fixture import stripped_ddl
from corpus.tools.canonical import canonical_views
from corpus.tools.canonical.canonical_certify import certify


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
    conn.execute("INSERT INTO tComposer (ID, name) VALUES (1, 'J. S. Bach')")
    conn.execute("INSERT INTO tCatalog (catalog, composer) VALUES ('BWV', 1)")
    conn.execute("INSERT INTO tWork (ID, catalog, catalog_number, title, section) "
                 "VALUES (1, 'BWV', '781', 'Invention', 'keyboard')")
    conn.execute("INSERT INTO tDerivation (ID, pass, version, ran_at) "
                 "VALUES (1, 'load', 'test', ?)", (RAN_AT,))
    # A REAL 64-char digest, not 'x': invariant 11 declares the length, and a fixture
    # that calls itself green has to be one.
    conn.execute("INSERT INTO tFile (ID, path, work, source, sha256, ppq, midi_format, "
                 "imported, derivation) VALUES (1, ?, 1, 'bwv', ?, 480, 1, ?, 1)",
                 (path, "0" * 64, RAN_AT))
    conn.execute("INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
                 "title_authority, genre, time_num, time_den, metre_authority, "
                 "preferred, preference_reason, derivation) VALUES "
                 "(1, 1, 1, 'single', '', 'none', '', 4, 4, 'midi', 1, 'only_file', 1)")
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
    return certify(db_path=db_path, sources_dir=sources, exclusions_path=exclusions)


def _broken(result, invariant: int) -> bool:
    return any(v.invariant == invariant for v in result.violations)


def check_a_sound_corpus_certifies_green(tmp_path) -> None:
    result = _run(tmp_path)
    assert result.green, [f"{v.invariant} {v.subject}: {v.message}"
                          for v in result.violations]
    assert result.reports, "a gate that reports nothing hides every legal state"


def check_inv1_rejects_a_source_neither_loaded_nor_refused(tmp_path) -> None:
    db_path, sources, exclusions = _corpus(tmp_path)
    make_file(os.path.join(sources, "bwv0782.mid"), tracks=[[on(60), off(60, t=480)]])
    result = certify(db_path=db_path, sources_dir=sources, exclusions_path=exclusions)
    assert _broken(result, 1)


def check_inv1_rejects_a_source_both_loaded_and_refused(tmp_path) -> None:
    result = _run(tmp_path,
                  "INSERT INTO tFileReject (path, sha256, kind, detail, stamp) "
                  "SELECT path, 'x', 'unidentified', 'both', 1 FROM tFile")
    assert _broken(result, 1)


def check_inv2_rejects_a_note_that_is_junk_and_doubtful(tmp_path) -> None:
    result = _run(tmp_path,
                  "INSERT INTO tNoteJunk (note, reason) VALUES (1, 'percussion')",
                  "INSERT INTO tNoteReleaseDoubt (note, doubt) VALUES (1, 'gate')")
    assert _broken(result, 2)


def check_inv3_rejects_an_invented_actuator(tmp_path) -> None:
    """The elision is not recoverable without a rebuild, so this is the one check that
    re-reads the file. An actuator the MIDI cannot account for is the failure mode."""
    result = _run(tmp_path,
                  "INSERT INTO tActuator (ID, movement, ordinal, derivation) "
                  "VALUES (9, 1, 9, 1)",
                  "INSERT INTO tNote (ID, actuator, midiNote, velocity, onset_tick, "
                  "release_tick, derivation) VALUES (9, 9, 60, 64, 0, 480, 1)")
    assert _broken(result, 3)


def check_inv4_rejects_a_numerator_one_metre(tmp_path) -> None:
    """An Allemande in 1/16 is a pickup bar read as a metre (finding 0220)."""
    result = _run(tmp_path, "UPDATE tMovement SET time_num = 1, time_den = 16")
    assert _broken(result, 4)


def check_inv4_rejects_a_numerator_one_metre_change(tmp_path) -> None:
    result = _run(tmp_path, "INSERT INTO tMovementMetre (movement, at_tick, num, den) "
                            "VALUES (1, 960, 1, 8)")
    assert _broken(result, 4)


def check_inv5_rejects_two_preferred_movements_in_one_set(tmp_path) -> None:
    """E18: the set is the query (work, ordinal). Two preferred readings make the
    corpus ambiguous about which music it presents."""
    result = _run(tmp_path,
                  "INSERT INTO tFile (ID, path, work, source, sha256, ppq, midi_format, "
                  f"imported, derivation) VALUES (2, 'other.mid', 1, 'named', 'y', 480, "
                  f"1, '{RAN_AT}', 1)",
                  "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
                  "title_authority, genre, metre_authority, preferred, "
                  "preference_reason, derivation) VALUES (2, 2, 1, 'single', '', "
                  "'none', '', 'none', 1, 'only_file', 1)",
                  # a real second member: a movement with no music is inv 7's case,
                  # not inv 5's, and would not join the set at all
                  "INSERT INTO tActuator (ID, movement, ordinal, derivation) "
                  "VALUES (3, 2, 1, 1)",
                  "INSERT INTO tNote (ID, actuator, midiNote, velocity, onset_tick, "
                  "release_tick, Duration, quantise_stamp, derivation) VALUES "
                  "(3, 3, 60, 64, 0, 480, 0.25, 1, 1)")
    assert _broken(result, 5)


def check_inv5_rejects_a_set_with_no_preferred_movement(tmp_path) -> None:
    """The mirror, and the one that loses music: nothing reading vMovement finds it."""
    result = _run(tmp_path,
                  "UPDATE tMovement SET preferred = 0, preference_reason = NULL")
    assert _broken(result, 5)


def check_inv6_rejects_a_junk_preferred_movement(tmp_path) -> None:
    result = _run(tmp_path,
                  "INSERT INTO tNoteJunk (note, reason) VALUES (1, 'percussion')",
                  "INSERT INTO tNoteJunk (note, reason) VALUES (2, 'percussion')")
    assert _broken(result, 6)


def check_inv7_rejects_an_actuator_with_no_note(tmp_path) -> None:
    """An actuator is a producer of sound; one that produces none is not an entity."""
    result = _run(tmp_path, "DELETE FROM tNote WHERE actuator = 2")
    assert _broken(result, 7)


def check_inv7_rejects_a_movement_with_no_actuator(tmp_path) -> None:
    result = _run(tmp_path,
                  "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
                  "title_authority, genre, metre_authority, preferred, "
                  "preference_reason, derivation) VALUES (3, 1, 7, 'single', '', "
                  "'none', '', 'none', 1, 'only_file', 1)")
    assert _broken(result, 7)


def check_inv8_rejects_a_duration_with_no_quantise_stamp(tmp_path) -> None:
    """A derived value whose pass is unnamed cannot be re-derived."""
    result = _run(tmp_path, "UPDATE tNote SET quantise_stamp = NULL")
    assert _broken(result, 8)


def check_inv8_rejects_a_row_naming_no_derivation(tmp_path) -> None:
    result = _run(tmp_path, "UPDATE tActuator SET derivation = 99")
    assert _broken(result, 8)


def check_inv9_rejects_a_refusal_with_no_reason(tmp_path) -> None:
    result = _run(tmp_path,
                  "INSERT INTO tFileReject (path, sha256, kind, detail, stamp) "
                  "VALUES ('mystery.mid', 'z', 'unidentified', '  ', 1)")
    assert _broken(result, 9)


def check_inv10_rejects_the_poisoned_view_name(tmp_path) -> None:
    """vPiece is poisoned so a stale legacy reader fails loudly rather than misjoining
    ids -- which is what it would do, since the id spaces do not correspond."""
    result = _run(tmp_path, "CREATE VIEW vPiece AS SELECT * FROM tMovement")
    assert _broken(result, 10)
