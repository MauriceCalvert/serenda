"""A synthetic canonical corpus for the harness tests (not collected: no _test suffix).

Hermetic on purpose. The corpus DBs are main-checkout only, so a corpus-backed test
SKIPS in a worktree -- and a guard that skips is a guard that proves nothing where the
work is actually done. Building the real schema in memory and populating it by hand costs
a few rows and buys a test that runs everywhere and pins the DESIGNED state rather than
whatever the installed corpus happens to hold today.

The schema is the real one (`create_schema` + `ensure_vmovement`), never a hand-rolled
subset: a fixture with its own idea of the schema stops testing the code the moment the
two drift.

NOT a duplicate of `provenance_fixture` (A007). That one builds a deliberately MINIMAL,
hand-rolled schema -- three tables and no notes -- because the membership gate reads
nothing else, and its minimality is the point: it proves the gate touches no more than it
claims. This one is for the readers BELOW that gate, which need real actuators and real
notes, so it must carry the real schema.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.canonical_dbio import mint_derivation
from corpus.tools.canonical.canonical_schema import create_schema
from corpus.tools.canonical.canonical_views import ensure_vmovement

STAMP = "2026-01-01T00:00:00"
WORK_KEY = "C major"          # parses via decorate_key.parse_key, so tonics resolve
_PPQ = 480
_STEP = 240                   # a quaver
_WHOLE = float(_PPQ * 4)
_PITCH = (48, 72)             # actuator 1 sits low (bass), actuator 2 high (melody)
_SPAN = 8                     # pitches walked before repeating, so histograms are not flat


@dataclass(frozen=True)
class MovementSpec:
    """One synthetic movement. `barred=False` models the 116 canonical movements the
    corpus declined to bar: NULL bar/beat for EVERY note, never partially."""
    movement: int
    metre_authority: str = "midi"
    time_num: int | None = 4
    time_den: int | None = 4
    barred: bool = True
    actuators: int = 1
    notes: int = 2


def _add_notes(conn: sqlite3.Connection, *, spec: MovementSpec, actuator: int,
               ordinal: int, derivation: int) -> None:
    for index in range(spec.notes):
        tick = index * _STEP
        bar = 1 + tick // int(_WHOLE) if spec.barred else None
        beat = 1.0 + (tick % int(_WHOLE)) / _PPQ if spec.barred else None
        conn.execute(
            "INSERT INTO tNote (ID, actuator, midiNote, velocity, onset_tick, "
            "release_tick, rawOffset, Offset, Duration, bar, beat, durationDoubt, "
            "derivation) VALUES (?, ?, ?, 64, ?, ?, ?, ?, 0.125, ?, ?, 0, ?)",
            (actuator * 1000 + index, actuator, _PITCH[ordinal - 1] + index % _SPAN,
             tick, tick + _STEP, tick / _WHOLE, tick / _WHOLE, bar, beat, derivation))


def _add_movement(conn: sqlite3.Connection, *, spec: MovementSpec,
                  derivation: int) -> None:
    conn.execute(
        "INSERT INTO tMovement (ID, file, ordinal, ordinal_authority, title, "
        "title_authority, time_num, time_den, metre_authority, preferred, "
        "preference_reason, derivation) "
        "VALUES (?, 1, ?, 'single', '', 'none', ?, ?, ?, 1, 'only_file', ?)",
        (spec.movement, spec.movement, spec.time_num, spec.time_den,
         spec.metre_authority, derivation))
    for ordinal in range(1, spec.actuators + 1):
        actuator = spec.movement * 10 + ordinal
        conn.execute("INSERT INTO tActuator (ID, movement, ordinal, derivation) "
                     "VALUES (?, ?, ?, ?)", (actuator, spec.movement, ordinal, derivation))
        _add_notes(conn, spec=spec, actuator=actuator, ordinal=ordinal,
                   derivation=derivation)


def build(*specs: MovementSpec) -> sqlite3.Connection:
    """A canonical-schema corpus holding exactly these movements, views included."""
    return _populate(sqlite3.connect(":memory:"), specs)


def build_file(path: str, *specs: MovementSpec) -> str:
    """The same corpus on DISK, returning its path.

    The gesture legs take a db_path and `open_ro` it themselves (they close the
    connection before reducing, so the read is one bulk query and not a live cursor), so
    an in-memory handle cannot reach them.
    """
    _populate(sqlite3.connect(path), specs).commit()
    return path


def _populate(conn: sqlite3.Connection,
              specs: tuple[MovementSpec, ...]) -> sqlite3.Connection:
    assert specs, "build: a corpus with no movements tests nothing; pass a MovementSpec."
    create_schema(conn)
    derivation = mint_derivation(conn, pass_name="load", version="test", ran_at=STAMP)
    conn.execute("INSERT INTO tComposer (ID, name) VALUES (1, 'J. S. Bach')")
    conn.execute("INSERT INTO tCatalog (catalog, composer) VALUES ('BWV', 1)")
    conn.execute("INSERT INTO tWork (ID, catalog, catalog_number, title, work_key) "
                 "VALUES (1, 'BWV', '846', 'Fixture', ?)", (WORK_KEY,))
    conn.execute(
        "INSERT INTO tFile (ID, path, work, source, sha256, ppq, midi_format, "
        "imported, derivation) VALUES (1, 'bwv0846.mid', 1, 'bwv', ?, ?, 1, ?, ?)",
        ("0" * 64, _PPQ, STAMP, derivation))
    for spec in specs:
        _add_movement(conn, spec=spec, derivation=derivation)
    ensure_vmovement(conn)
    return conn
