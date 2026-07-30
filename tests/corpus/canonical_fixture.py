"""Shared helpers for the canonical-loader test battery (not collected: no _test suffix).

Fixtures are SYNTHETIC MIDI written in-test with mido (spec S11): a test whose fixture
is a build artefact dies with that artefact. ``load_fixture`` saves the tracks to a
real file (mido appends end_of_track on save, exactly as real encoders do) and loads
it into an in-memory canonical DB with a FIXED ran_at, so re-load comparisons are
byte-exact.
"""
from __future__ import annotations

import sqlite3

import mido

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.canonical_schema import create_schema
from corpus.tools.canonical.midi_load.load_source import load_file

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


def load_fixture(tmp_path, *, tracks: list[list[mido.messages.BaseMessage]],
                 ppq: int = 480) -> sqlite3.Connection:
    path = make_file(str(tmp_path / "fixture.mid"), tracks=tracks, ppq=ppq)
    conn = fresh_db()
    derivation = mint_derivation(conn, pass_name="load", version="test", ran_at=RAN_AT)
    load_file(conn, path=path, derivation=derivation, imported=RAN_AT)
    return conn


def note_rows(conn: sqlite3.Connection) -> list[tuple]:
    """(midiNote, channel, onset_tick, release_tick, junk_reason, release_doubt).

    The last two are sparse RELATIONS, not columns (schema S7), LEFT JOINed back here
    so these fixtures keep asserting what the loader JUDGED rather than where it
    happened to store the judgement.
    """
    return conn.execute(
        "SELECT n.midiNote, n.channel, n.onset_tick, n.release_tick, j.reason, "
        "d.doubt FROM tNote n "
        "LEFT JOIN tNoteJunk j ON j.note = n.ID "
        "LEFT JOIN tNoteReleaseDoubt d ON d.note = n.ID "
        "ORDER BY n.ID").fetchall()


def event_rows(conn: sqlite3.Connection) -> list[tuple]:
    """(kind, at_tick, channel, num, num2, text) in seq order."""
    return conn.execute(
        "SELECT kind, at_tick, channel, num, num2, text FROM tEvent "
        "ORDER BY track, seq").fetchall()


def on(pitch: int, *, t: int = 0, ch: int = 0, vel: int = 64) -> mido.Message:
    return mido.Message("note_on", note=pitch, velocity=vel, channel=ch, time=t)


def off(pitch: int, *, t: int = 0, ch: int = 0) -> mido.Message:
    return mido.Message("note_off", note=pitch, velocity=0, channel=ch, time=t)
