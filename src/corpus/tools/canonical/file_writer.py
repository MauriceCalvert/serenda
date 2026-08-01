"""E17's imperative half: write one planned file, or its refusal (A008 edge).

Insertion order is fixed -- movements by ordinal, actuators by ordinal, then each
actuator's notes in parse order -- so autoincrement ids are deterministic and the
byte-identical re-load gate can hold.

Only GIVEN columns and load judgements are written. Every derived tNote column
(rawOffset, Offset, Duration, bar, beat, durationDoubt) stays NULL for the later stamped
quantise pass, and `preferred` stays 0 until selection runs: a movement is not preferred
because it was written first.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.file_plan import FilePlan, FileReject, MovementPlan


def write_reject(conn: sqlite3.Connection, *, reject: FileReject, sha256: str,
                 derivation: int) -> None:
    """Record a refusal. Keyed by PATH: a refused file has no tFile row (E17)."""
    conn.execute(
        "INSERT INTO tFileReject (path, sha256, kind, detail, stamp) "
        "VALUES (?, ?, ?, ?, ?)",
        (reject.path, sha256, reject.kind, reject.detail, derivation))


def write_file(conn: sqlite3.Connection, *, plan: FilePlan, sha256: str, ppq: int,
               midi_format: int, imported: str, derivation: int,
               instruments: dict[str, int]) -> int:
    """Write the file, its movements, their actuators and their notes; returns tFile.ID."""
    dup = conn.execute("SELECT ID FROM tFile WHERE path = ?", (plan.path,)).fetchone()
    assert dup is None, (
        f"{plan.path!r} is already loaded (tFile ID {dup[0] if dup else '?'}). A file is "
        f"loaded exactly once; re-loading is a fresh-DB operation.")
    cur = conn.execute(
        "INSERT INTO tFile (path, work, source, sha256, ppq, midi_format, imported, "
        "derivation) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (plan.path, plan.work_id, plan.source, sha256, ppq, midi_format, imported,
         derivation))
    file_id = int(cur.lastrowid)
    for movement in sorted(plan.movements, key=lambda m: m.ordinal):
        _write_movement(conn, movement=movement, file_id=file_id,
                        derivation=derivation, instruments=instruments)
    return file_id


def _write_movement(conn: sqlite3.Connection, *, movement: MovementPlan, file_id: int,
                    derivation: int, instruments: dict[str, int]) -> None:
    metre = movement.metre
    cur = conn.execute(
        "INSERT INTO tMovement (file, ordinal, ordinal_authority, title, "
        "title_authority, genre, time_num, time_den, metre_authority, origin_tick, "
        "key_sig, key, key_authority, derivation) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (file_id, movement.ordinal, movement.ordinal_authority, movement.title,
         movement.title_authority, movement.genre, metre.time_num, metre.time_den,
         metre.authority, metre.origin_tick, metre.key_sig, movement.key.key,
         movement.key.authority, derivation))
    movement_id = int(cur.lastrowid)
    conn.executemany(
        "INSERT INTO tMovementMetre (movement, at_tick, num, den) VALUES (?, ?, ?, ?)",
        [(movement_id, at_tick, num, den) for at_tick, num, den in metre.changes])
    for actuator in movement.actuators:
        _write_actuator(conn, actuator=actuator, movement_id=movement_id,
                        derivation=derivation, instruments=instruments)


def _write_actuator(conn: sqlite3.Connection, *, actuator, movement_id: int,
                    derivation: int, instruments: dict[str, int]) -> None:
    cur = conn.execute(
        "INSERT INTO tActuator (movement, ordinal, derivation) VALUES (?, ?, ?)",
        (movement_id, actuator.ordinal, derivation))
    actuator_id = int(cur.lastrowid)
    if actuator.instrument is not None:
        conn.execute(
            "INSERT INTO tActuatorInstrument (actuator, instrument) VALUES (?, ?)",
            (actuator_id, instruments[actuator.instrument]))
    conn.executemany(
        "INSERT INTO tNote (actuator, midiNote, velocity, onset_tick, release_tick, "
        "derivation) VALUES (?, ?, ?, ?, ?, ?)",
        [(actuator_id, n.midi_note, n.velocity, n.onset_tick, n.release_tick,
          derivation) for n in actuator.notes])
    _write_note_marks(conn, actuator=actuator, actuator_id=actuator_id)


def _write_note_marks(conn: sqlite3.Connection, *, actuator, actuator_id: int) -> None:
    """The two sparse note relations: a row exists only where the fact does.

    The ids are read back rather than assumed contiguous. tNote was just inserted for a
    BRAND NEW actuator, so this actuator's rows are exactly the notes above, and ORDER BY
    ID replays the insertion order the byte-identical gate depends on.
    """
    note_ids = [int(r[0]) for r in conn.execute(
        "SELECT ID FROM tNote WHERE actuator = ? ORDER BY ID", (actuator_id,))]
    assert len(note_ids) == len(actuator.notes), (
        f"actuator {actuator_id} holds {len(note_ids)} tNote rows but the plan carried "
        f"{len(actuator.notes)} notes -- the note marks would attach to the wrong ids")
    paired = list(zip(note_ids, actuator.notes))
    conn.executemany("INSERT INTO tNoteJunk (note, reason) VALUES (?, ?)",
                     [(i, n.junk_reason) for i, n in paired if n.junk_reason])
    conn.executemany("INSERT INTO tNoteReleaseDoubt (note, doubt) VALUES (?, ?)",
                     [(i, n.release_doubt) for i, n in paired if n.release_doubt])
