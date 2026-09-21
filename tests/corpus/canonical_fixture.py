"""Shared helpers for the canonical-loader test battery (not collected: no _test suffix).

Fixtures are SYNTHETIC MIDI written in-test with mido (SPEC section 11): a test whose fixture
is a build artefact dies with that artefact. ``load_fixture`` saves the tracks to a
real file (mido appends end_of_track on save, exactly as real encoders do) and loads
it into an in-memory canonical DB with a FIXED ran_at, so re-load comparisons are
byte-exact.
"""
from __future__ import annotations

import sqlite3

import mido

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.canonical_inputs import stamp_inputs
from corpus.tools.canonical.canonical_schema import create_schema
from corpus.tools.canonical.file_plan import plan_file
from corpus.tools.canonical.file_writer import write_file
from corpus.tools.canonical.instrument_map import load_instrument_map
from corpus.tools.canonical.midi_load.source_reader import read_source
from corpus.tools.canonical.source_names import SourceName
from corpus.tools.canonical.source_rules_load import load_movement_rules
from corpus.tools.canonical.work_identify import populate_instruments

import os

_PKG = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..", "..", "src", "corpus", "tools", "canonical"))
_RULES = load_movement_rules(os.path.join(_PKG, "movement_rules.yaml"))
_INSTRUMENTS = load_instrument_map(os.path.join(_PKG, "gm_instruments.yaml"))

RAN_AT = "2026-01-01T00:00:00"


def make_file(path: str, *, tracks: list[list[mido.messages.BaseMessage]],
              ppq: int = 480) -> str:
    mid = mido.MidiFile(ticks_per_beat=ppq)
    for msgs in tracks:
        track = mido.MidiTrack()
        track.extend(msgs)
        mid.tracks.append(track)
    mid.save(path)
    return path


def fresh_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    return conn


def load_into(conn: sqlite3.Connection, path: str, *, number: str = "781",
              title: str = "Invention", genre: str = "",
              work_key: str | None = None) -> sqlite3.Connection:
    """Run the merged pass over an EXISTING file into an EXISTING schema'd connection.

    Split out of `load_path` so a battery that needs a FILE-backed database (certify opens
    read-only by path, and a gate that could write is not a gate) runs the same merged pass
    rather than a second hand-rolled one. One definition of "load a fixture" (A007).
    """
    # The INPUT fingerprint (#0473) is part of a built corpus, not an extra: certify
    # invariant 17 reads it, and a fixture that stopped short of it would describe a state
    # the build never leaves behind. It stamps the REAL package YAMLs, which is what this
    # fixture really does read (`_RULES`, `_INSTRUMENTS` above).
    stamp_inputs(conn, ran_at=RAN_AT)
    derivation = mint_derivation(conn, pass_name="load", version="test", ran_at=RAN_AT)
    conn.execute("INSERT INTO tComposer (ID, name) VALUES (1, 'J. S. Bach')")
    conn.execute("INSERT INTO tCatalog (catalog, composer) VALUES ('BWV', 1)")
    conn.execute("INSERT INTO tWork (ID, catalog, catalog_number, title, section, genre, "
                 "work_key) VALUES (1, 'BWV', ?, ?, 'keyboard', ?, ?)",
                 (number, title, genre, work_key))
    roster = populate_instruments(conn, instruments=_INSTRUMENTS)
    parse = read_source(path=path)
    name = SourceName(path=path, catalog="BWV", number=number, letter="", ordinal=None,
                      authority="", confidence=1.0, title="", shift_group="")
    # `work_genre` is handed in exactly as `load_pass` hands it in (`work.work_genre`).
    # Omitting it let this fixture write a corpus the real loader cannot produce: a work
    # with a genre and a movement without one, where #0252 rule 2 would have inherited it.
    # Certify invariant 18 (#0390) is what found that, which is the invariant working.
    plan = plan_file(parse=parse, name=name, work_id=1, catalog_number=number,
                     rules=_RULES, instruments=_INSTRUMENTS, catalogue_movements={},
                     source_family="bwv", work_genre=genre or None)
    write_file(conn, plan=plan, sha256=parse.sha256, ppq=parse.ppq,
               midi_format=parse.midi_format, imported=RAN_AT, derivation=derivation,
               instruments=roster)
    return conn


def prefer_all(conn: sqlite3.Connection) -> None:
    """Mark every movement preferred with reason `only_file`.

    The real chain reaches this through `select_preferred`, which ranks a (work, ordinal)
    competition set on measured quality (E18). A fixture holds ONE file per work, so the
    set has one member and `only_file` is the verdict selection would itself record --
    the shortcut asserts nothing selection would not.
    """
    conn.execute("UPDATE tMovement SET preferred = 1, preference_reason = 'only_file'")


def load_path(path: str) -> sqlite3.Connection:
    """Run the merged pass over an EXISTING file, with identification short-circuited."""
    return load_into(fresh_db(), path)


def load_fixture(tmp_path, *, tracks: list[list[mido.messages.BaseMessage]],
                 ppq: int = 480) -> sqlite3.Connection:
    """Write the tracks and run the MERGED load pass over them (E17).

    Identification is short-circuited -- the work is handed in rather than resolved from
    the filename -- because this battery is about the loader's note-pairing JUDGEMENTS,
    and `canonical_identify_test` owns the filename question. Everything downstream of
    the parse is the real path: plan_file elides (track, channel) into actuators, and
    file_writer writes them.
    """
    return load_path(make_file(str(tmp_path / "bwv0781.mid"), tracks=tracks, ppq=ppq))


def note_rows(conn: sqlite3.Connection) -> list[tuple]:
    """(midiNote, actuator_ordinal, onset_tick, release_tick, junk_reason, release_doubt).

    The second field used to be `channel`. The channel is elided into the ACTUATOR at
    load and dropped (E5/E6), and the actuator ordinal carries the same distinction at
    the level the model keeps: two channels in one track are two actuators, 1 and 2. A
    fixture that still asserted on a channel would be asserting on a coordinate the
    corpus deliberately does not hold.

    The last two are sparse RELATIONS, not columns, LEFT JOINed back here so these
    fixtures keep asserting what the loader JUDGED rather than where it happened to
    store the judgement.
    """
    return conn.execute(
        "SELECT n.midiNote, a.ordinal, n.onset_tick, n.release_tick, j.reason, "
        "d.doubt FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
        "LEFT JOIN tNoteJunk j ON j.note = n.ID "
        "LEFT JOIN tNoteReleaseDoubt d ON d.note = n.ID "
        "ORDER BY n.ID").fetchall()


def actuator_rows(conn: sqlite3.Connection) -> list[tuple]:
    """(movement_ordinal, actuator_ordinal, instrument) -- the elision's result.

    Replaces `event_rows`. tEvent is gone: transport never enters the model (E5), and
    the three kinds that ARE facts about surviving entities are rescued into them --
    program_change into tActuatorInstrument, track_name and marker into a movement's
    title and ordinal. Those are asserted where they now live.
    """
    return conn.execute(
        "SELECT m.ordinal, a.ordinal, i.name FROM tActuator a "
        "JOIN tMovement m ON m.ID = a.movement "
        "LEFT JOIN tActuatorInstrument ai ON ai.actuator = a.ID "
        "LEFT JOIN tInstrument i ON i.ID = ai.instrument "
        "ORDER BY m.ordinal, a.ordinal").fetchall()


def on(pitch: int, *, t: int = 0, ch: int = 0, vel: int = 64) -> mido.Message:
    return mido.Message("note_on", note=pitch, velocity=vel, channel=ch, time=t)


def off(pitch: int, *, t: int = 0, ch: int = 0) -> mido.Message:
    return mido.Message("note_off", note=pitch, velocity=0, channel=ch, time=t)
