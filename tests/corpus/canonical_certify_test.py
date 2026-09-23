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

The harness that builds the breakable corpus lives in `certify_reject_fixture`
(M008, #0210); what remains here is one fixture per invariant.
"""
from __future__ import annotations

import os
import sqlite3

from canonical_fixture import RAN_AT, make_file, off, on
from certify_fixture import catalogue_path, played_roots
from certify_reject_fixture import _broken, _corpus, _run
from corpus.tools.canonical.canonical_certify import certify

# The same BWV 781 record set `certify_fixture.catalogue_path` writes, with a GENRE on
# movement 1. Invariant 18's two directions need a catalogue that states one: the shared
# fixture deliberately states none, so a movement can only ever LOSE a genre against it.
_STATED_CATALOGUE = """
- catalog: BWV
  number: '781'
  title: Invention
  section: keyboard
  movements:
  - ordinal: 1
    title: Invention
    genre: invention
  - ordinal: 2
    title: Second
"""


def check_a_sound_corpus_certifies_green(tmp_path) -> None:
    result = _run(tmp_path)
    assert result.green, [f"{v.invariant} {v.subject}: {v.message}"
                          for v in result.violations]
    assert result.reports, "a gate that reports nothing hides every legal state"


def check_inv1_rejects_a_source_neither_loaded_nor_refused(tmp_path) -> None:
    db_path, sources, exclusions = _corpus(tmp_path)
    make_file(os.path.join(sources, "bwv0782.mid"), tracks=[[on(60), off(60, t=480)]])
    result = certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                     exclusions_path=exclusions,
                     catalogue_path=catalogue_path(tmp_path))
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
                  "title_authority, genre, metre_authority, key_authority, preferred, "
                  "preference_reason, derivation) VALUES (2, 2, 1, 'single', '', "
                  "'none', '', 'none', 'none', 1, 'only_file', 1)",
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
                  "title_authority, genre, metre_authority, key_authority, preferred, "
                  "preference_reason, derivation) VALUES (3, 1, 7, 'single', '', "
                  "'none', '', 'none', 'none', 1, 'only_file', 1)")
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


def check_inv11_rejects_a_grid_not_measured_from_the_notated_origin(tmp_path) -> None:
    """The reject fixture the origin_tick rule did not have (#0225).

    Its previous form constrained the column only to ITSELF -- non-negative, and at or
    before the first onset -- and every one of the 443 movements the built corpus left
    rotated satisfied both, because being SMALLER than the first onset is exactly the
    rotated case. Here the notes move a quaver later while their stamped offsets stay at 0,
    which is precisely what `min(onset_tick)` anchoring produces, and the rule must catch it.
    """
    result = _run(tmp_path, "UPDATE tNote SET onset_tick = 240, release_tick = 720")
    assert _broken(result, 11)


def check_inv11_accepts_a_grid_measured_from_the_notated_origin(tmp_path) -> None:
    """The same movement with its offsets moved WITH the notes: a leading rest is legal and
    must pass. Without this, the check above would also pass if the rule simply rejected
    every movement whose first note is not at its origin."""
    result = _run(tmp_path,
                  "UPDATE tNote SET onset_tick = 240, release_tick = 720, "
                  "rawOffset = 0.125, Offset = 0.125")
    assert not _broken(result, 11), [
        f"{v.subject}: {v.message}" for v in result.violations if v.invariant == 11]


def check_inv17_rejects_a_source_edited_in_place(tmp_path) -> None:
    """#0473's centre: invariant 1 compares BASENAMES and opens no file, so a source
    rewritten after the build certified GREEN. Invariant 17 reads `tFile.sha256` back
    against the bytes on disk, which is the only question that can catch it."""
    db_path, sources, exclusions = _corpus(tmp_path)
    make_file(os.path.join(sources, "bwv0781.mid"),
              tracks=[[on(72), off(72, t=480)], [on(55), off(55, t=480)]])
    result = certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                     exclusions_path=exclusions,
                     catalogue_path=catalogue_path(tmp_path))
    assert _broken(result, 17)
    assert not _broken(result, 1), "invariant 1 cannot see this, which is why 17 exists"


def check_inv17_rejects_a_changed_rule_file(tmp_path) -> None:
    """A catalogue or rule-YAML edit after the build. The STAMP is doctored rather than the
    file -- the comparison is symmetric, and a test may not rewrite the checkout's own
    `selection_rules.yaml`."""
    result = _run(tmp_path, "UPDATE tBuildInput SET sha256 = '" + "0" * 64 + "' "
                            "WHERE name = 'selection_rules.yaml'")
    assert _broken(result, 17)


def check_inv17_rejects_a_corpus_that_never_recorded_its_inputs(tmp_path) -> None:
    """A corpus with no `tBuildInput` rows cannot say which catalogue or rule files it was
    built from. That is a VIOLATION, not an ABSENT report -- the same treatment invariant
    16 gives a missing tGenre, and for the same reason: it is not an earlier stage of the
    build, it is a corpus whose gate has nothing to check against."""
    result = _run(tmp_path, "DELETE FROM tBuildInput")
    assert _broken(result, 17)


def check_inv17_rejects_a_source_path_stored_in_a_non_canonical_form(tmp_path) -> None:
    """The 2026-09-21 near-miss, as a fixture. A rebuild launched with a forward-slashed
    `--sources` stored every path as `E:/Music/midi/Bach` + a backslash + the name;
    `os.path.basename` splits on both separators, so invariant 1 saw nothing and certify
    passed it GREEN. Invariant 17 compares the PATH, so the spelling has to be the one the
    build would store."""
    db_path, sources, exclusions = _corpus(tmp_path)
    conn = sqlite3.connect(db_path)
    conn.execute("UPDATE tFile SET path = REPLACE(path, ?, ?)", (os.sep, "/"))
    conn.commit()
    conn.close()
    result = certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                     exclusions_path=exclusions,
                     catalogue_path=catalogue_path(tmp_path))
    assert _broken(result, 17)
    assert not _broken(result, 1), "invariant 1 compares basenames, so it passes this"


def check_inv18_rejects_a_genre_written_outside_the_build(tmp_path) -> None:
    """#0390, and #0383 is the case it is built from. 21 preferred sections of BWV 910-916
    carried `toccata` against the catalogue's ruled refusal of that whole family, written
    into `canonical.db` outside `build_canonical`. `toccata` is a legal movement form, so
    invariant 16 passed every one of them and the mandatory gate certified GREEN."""
    result = _run(tmp_path, "UPDATE tMovement SET genre = 'toccata'")
    assert _broken(result, 18)
    assert not _broken(result, 16), (
        "the out-of-band value is a LEGAL genre -- if invariant 16 fired here, this "
        "fixture would not be testing the join at all")


def check_inv18_rejects_a_genre_the_catalogue_states_and_the_corpus_lacks(tmp_path) -> None:
    """The other direction, and it is what keeps the gate falsifiable: an invariant that
    simply refused every non-blank genre would pass the fixture above. Here the CATALOGUE
    states a genre for an attested ordinal and the corpus carries none, so the movement
    would GAIN one at the next rebuild -- the corpus disagrees with its own catalogue."""
    db_path, sources, exclusions = _corpus(tmp_path)
    conn = sqlite3.connect(db_path)
    # `filename` rather than `single`: a record is only reachable for a movement whose
    # ordinal some source ATTESTED (#0252), so a `single` movement never reads one.
    conn.execute("UPDATE tMovement SET ordinal_authority = 'filename'")
    conn.commit()
    conn.close()
    stated = str(tmp_path / "stated.yaml")
    with open(stated, "w", encoding="ascii") as handle:
        handle.write(_STATED_CATALOGUE)
    result = certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                     exclusions_path=exclusions,
                     catalogue_path=stated)
    assert _broken(result, 18)


def check_inv18_accepts_a_movement_carrying_the_genre_its_record_states(tmp_path) -> None:
    """The must-NOT-reject half of the pair above: the same corpus, the same catalogue, with
    the genre the join produces actually in the column. Without this, the check above would
    also pass if the rule rejected every movement the catalogue names."""
    db_path, sources, exclusions = _corpus(tmp_path)
    conn = sqlite3.connect(db_path)
    conn.execute("UPDATE tMovement SET ordinal_authority = 'filename', genre = 'invention'")
    conn.commit()
    conn.close()
    stated = str(tmp_path / "stated.yaml")
    with open(stated, "w", encoding="ascii") as handle:
        handle.write(_STATED_CATALOGUE)
    result = certify(db_path=db_path, roots=played_roots(tmp_path, sources),
                     exclusions_path=exclusions,
                     catalogue_path=stated)
    assert not _broken(result, 18), [
        f"{v.subject}: {v.message}" for v in result.violations if v.invariant == 18]
