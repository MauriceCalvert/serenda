"""One census movement read off its corpus: actuators, metre, clock, composer -- or why it cannot be read.

Canonical movements come through the S0 reader (`nvoice_stream_read.read_actuators`: the tNote chain,
junk notes left out); legacy pieces through `nvoice_legacy_read`. A movement is refused, with its reason,
when it has no metre, or when a legacy numerator-1 signature stands in for a metre (CLAUDE.md: an
anacrusis marker, never a metre). Legacy tracks are placed by the reader's clock rule, and `clock_stray` says
how far each strays from the file's raw clock; the census refuses a movement whose PART strays too far.

A metre CHANGE is read, not refused (the S0 families refuse it; the census does not need to): the
`tMovementMetre` rows become the piecewise bar clock `nvoice_parts_piece.bar_lines` builds, in the
movement's own whole-note time -- (at_tick - origin_tick) / (4 ppq), the origin tNote.Offset is measured
from. The corpus's own bar column follows the same clock (BWV 1066.2: a 2/8 pickup is bar 1, 3/2 after).
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Mapping, Sequence

from nvoice_legacy_read import LEGACY_PPQ, read_legacy
from nvoice_movement_key import resolve
from nvoice_parts_address import PartsAddress
from nvoice_settings import QUARTERS_PER_WHOLE
from nvoice_stream_read import TickNote, read_actuators

_MOVEMENT_SQL = "SELECT ppq, time_num, time_den, composer FROM vMovement WHERE ID = ?"
_METRE_CHANGES_SQL = ("SELECT r.at_tick - m.origin_tick, r.num, r.den FROM tMovementMetre r JOIN tMovement m "
                      "ON m.ID = r.movement WHERE r.movement = ? ORDER BY r.at_tick")
_PROGRAMS_SQL = ("SELECT a.ordinal, i.name FROM tActuator a JOIN tActuatorInstrument ai ON ai.actuator = a.ID "
                 "JOIN tInstrument i ON i.ID = ai.instrument WHERE a.movement = ?")


@dataclass(frozen=True)
class SourceMovement:
    address: PartsAddress
    composer: str
    metre: tuple[int, int] | None
    metre_changes: tuple[tuple[float, int, int], ...]   # (whole notes from the movement start, num, den)
    ppq: int
    actuators: tuple[tuple[int, tuple[TickNote, ...]], ...]
    programs: Mapping[int, str]      # a source program name per actuator: a HINT for review, never a selection
    refusal: str
    clock_stray: Mapping[int, float]  # legacy: an actuator's worst distance from its file's raw clock (whole notes)

    def rows(self) -> dict[int, Sequence[TickNote]]:
        return {o: r for o, r in self.actuators}


def read_canonical(conn: sqlite3.Connection, address: PartsAddress) -> SourceMovement:
    assert address.key is not None, f"read_canonical: {address.label} is a legacy address"
    movement = resolve(conn, [address.key])[address.key]
    ppq, num, den, composer = conn.execute(_MOVEMENT_SQL, (movement,)).fetchone()
    whole = QUARTERS_PER_WHOLE * int(ppq)
    changes = tuple((int(t) / whole, int(n), int(d)) for t, n, d in conn.execute(_METRE_CHANGES_SQL, (movement,)))
    refusal = "unbarred: the movement states no metre" if num is None else ""
    actuators = tuple((o, tuple(rows)) for o, rows in read_actuators(conn, movement))
    programs = {int(o): str(n) for o, n in conn.execute(_PROGRAMS_SQL, (movement,)).fetchall()}
    return SourceMovement(address, str(composer), None if num is None else (int(num), int(den)), changes, int(ppq),
                          actuators, programs, refusal, {})


def read_legacy_movement(conn: sqlite3.Connection, address: PartsAddress) -> SourceMovement:
    piece = read_legacy(conn, address.file)
    refusal = ("no metre: tMeta states no timenum/timeden" if piece.metre is None
               else f"numerator-1 signature {piece.metre[0]}/{piece.metre[1]} is an anacrusis marker, never a metre"
               if piece.metre[0] == 1 else "")
    return SourceMovement(address, address.db, piece.metre, (), LEGACY_PPQ, piece.tracks, dict(piece.programs), refusal,
                          {number: stray for number, _, stray in piece.clocks})


def read_source(conns: Mapping[str, sqlite3.Connection], address: PartsAddress) -> SourceMovement:
    assert address.db in conns, f"read_source: no open corpus {address.db!r} for {address.label}"
    reader = read_canonical if address.is_canonical else read_legacy_movement
    return reader(conns[address.db], address)
