"""Falsifiable tests for the canonical .note reader (#0248): the vMovement/vNoteStrict mapping.

Locks the header decisions (key split + accidental fold, modal/ambiguous withholding, dropped
Tempo/Polyphony) and the note read (ordering, metre-refused exclusion, limit/piece filters).
"""
from __future__ import annotations

import sqlite3
from fractions import Fraction

import pytest

from corpus.tools.sample_read_canonical import (_tonic_mode, is_canonical, load_meta,
                                                load_notes)


def check_tonic_mode_splits_key_and_folds_accidentals() -> None:
    assert _tonic_mode("C major") == ("C", "major")
    assert _tonic_mode("A minor") == ("A", "minor")
    assert _tonic_mode("C\u266f minor") == ("C#", "minor")   # sharp glyph -> ASCII name
    assert _tonic_mode("A\u266d major") == ("Ab", "major")   # flat glyph -> ASCII name


def check_tonic_mode_withholds_modal_ambiguous_and_absent() -> None:
    # REJECT: a mode the major/minor .note header cannot express, a double/ambiguous key, or none.
    assert _tonic_mode("C Dorian") == ("missing", "missing")
    assert _tonic_mode("A major / G major") == ("missing", "missing")
    assert _tonic_mode(None) == ("missing", "missing")
    assert _tonic_mode("C") == ("missing", "missing")


def _canonical_conn() -> sqlite3.Connection:
    """Two movements: mv1 metred, keyed, one instrument, carrying a JUNK note and a duration-doubt
    note; mv2 metre-refused and keyless. Notes read via tNote -> tActuator (junk excluded)."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(
        "CREATE TABLE _mv (ID INT, sourceFile TEXT, notes INT, time_num INT, time_den INT,"
        " key TEXT, actuators INT);"
        "CREATE VIEW vMovement AS SELECT * FROM _mv;"
        "CREATE TABLE tNote (ID INT, actuator INT, midiNote INT, Offset REAL, Duration REAL,"
        " bar INT, beat REAL, onset_tick INT, durationDoubt INT);"
        "CREATE TABLE tActuator (ID INT, movement INT, ordinal INT);"
        "CREATE TABLE tMovement (ID INT, file INT, origin_tick INT);"
        "CREATE TABLE tFile (ID INT, ppq INT);"
        "CREATE TABLE tActuatorInstrument (actuator INT, instrument TEXT);"
        "CREATE TABLE tNoteJunk (note INT, reason TEXT);"
        "INSERT INTO _mv VALUES (1,'E:\\x\\bwv1.mid',3,4,4,'C major',2),"
        "                       (2,'E:\\x\\bwv2.mid',2,NULL,NULL,NULL,1);"
        "INSERT INTO tActuator VALUES (10,1,1),(11,1,2),(20,2,1);"
        "INSERT INTO tMovement VALUES (1,1,0),(2,2,0);"
        "INSERT INTO tFile VALUES (1,120),(2,120);"   # ppq 120: a whole note is 480 ticks
        "INSERT INTO tActuatorInstrument VALUES (10,'Violin');"
        # mv1: n1/n2 tie at onset 0; n3 later, duration-DOUBTFUL (its raw length still emitted);
        # n4 is JUNK (must be dropped); mv2's only note is metre-refused (bar NULL).
        "INSERT INTO tNote VALUES (101,10,72,0.0,0.25,1,1.0,0,0), (102,11,60,0.0,0.25,1,1.0,0,0),"
        "                         (103,10,74,0.25,0.5,1,2.0,120,1), (104,10,50,0.125,0.25,1,1.5,60,0),"
        "                         (201,20,55,0.0,0.5,NULL,NULL,0,0);"
        "INSERT INTO tNoteJunk VALUES (104,'overlap');"
    )
    conn.commit()
    return conn


def check_is_canonical_detects_vmovement() -> None:
    assert is_canonical(_canonical_conn()) is True
    legacy = sqlite3.connect(":memory:")
    legacy.executescript("CREATE VIEW vPiece AS SELECT 1 AS ID;")
    assert is_canonical(legacy) is False


def check_load_meta_maps_the_note_header() -> None:
    meta = load_meta(_canonical_conn())
    row = meta[1]
    assert row["sourceFile"].endswith("bwv1.mid")
    assert (row["InferPitch"], row["InferMode"]) == ("C", "major")
    assert row["TimeNum"] == 4 and row["TimeDen"] == 4
    assert row["Tempo"] == "missing" and row["Polyphony"] == "missing"   # canonical drops both
    assert row["Tracks"] == 2                                            # actuator count
    assert row["NumInstruments"] == 1 and row["Instruments"] == "Violin"


def check_load_meta_withholds_missing_facts() -> None:
    meta = load_meta(_canonical_conn())
    row = meta[2]                                    # metre-refused, keyless, no instrument
    assert row["InferPitch"] == "missing" and row["TimeNum"] == "missing"
    assert row["Instruments"] == "missing" and row["NumInstruments"] == 0


def check_load_notes_orders_excludes_metreless_and_junk() -> None:
    notes = load_notes(_canonical_conn(), limit=None, piece_id=None)
    assert set(notes) == {1}, notes                  # mv2's only note is metre-refused -> excluded
    # a tie at onset 0 resolves highest-midi first, then the later onset; the junk note (midi 50)
    # is dropped entirely
    assert [midi for *_, midi in notes[1]] == [72, 60, 74], notes[1]


def check_load_notes_keeps_raw_duration_on_a_doubtful_note() -> None:
    # the duration-doubt note (midi 74) keeps its RAW length -- vNoteStrict would NULL it, and the
    # .note format has no NULL duration to emit.
    notes = load_notes(_canonical_conn(), limit=None, piece_id=None)
    doubtful = [t for t in notes[1] if t[5] == 74][0]
    assert doubtful[1] == 0.5, doubtful               # (offset, DURATION, track, bar, beat, midi)


def check_load_notes_reads_exact_times() -> None:
    # tick 120 at ppq 120 is a quarter: the offset comes from the ticks as an exact Fraction, never the float.
    later = [t for t in load_notes(_canonical_conn(), limit=None, piece_id=None)[1] if t[5] == 74][0]
    assert isinstance(later[0], Fraction) and later[0] == Fraction(1, 4), later
    assert isinstance(later[1], Fraction) and later[1] == Fraction(1, 2), later


def check_load_notes_rejects_an_offset_the_ticks_disagree_with() -> None:
    # REJECT: a stored Offset that is not (onset_tick - origin_tick) / (4 ppq) -- a stale stamp.
    conn = _canonical_conn()
    conn.execute("UPDATE tNote SET Offset = 0.3 WHERE ID = 103")
    with pytest.raises(AssertionError, match="quantise stamp and the ticks disagree"):
        load_notes(conn, limit=None, piece_id=None)


def check_load_notes_rejects_a_duration_no_tick_count_wrote() -> None:
    # REJECT: a Duration that is no small-denominator Fraction cannot be read back exactly.
    conn = _canonical_conn()
    conn.execute("UPDATE tNote SET Duration = 0.1234567891 WHERE ID = 103")
    with pytest.raises(AssertionError, match="not written by canonical_quantise"):
        load_notes(conn, limit=None, piece_id=None)


def check_load_notes_limit_and_piece_filter() -> None:
    assert [m for *_, m in load_notes(_canonical_conn(), 2, None)[1]] == [72, 60]
    assert set(load_notes(_canonical_conn(), None, 1)) == {1}
    assert load_notes(_canonical_conn(), None, 2) == {}   # a metre-less movement yields nothing
