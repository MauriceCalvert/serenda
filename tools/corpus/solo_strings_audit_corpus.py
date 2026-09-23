"""What the canonical corpus says about one movement, read by catalogue triple (solo-string audit).

Part of `tools/corpus/solo_strings_audit.py` (violin_prelude.md S5.1). The corpus is opened READ-ONLY
(a `file:` URI with `mode=ro`) and a movement is selected by (catalog, catalog_number, ordinal)
among PREFERRED movements -- never by a stored movement id, and never through `vMovementStrict`,
which drops BWV 1006/1. The metre map is the corpus's own (`canonical_quantise.movement_metre`), so
the audit bars a movement exactly as `tNote.bar` does (A007).
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.canonical_quantise import movement_metre
from corpus.tools.canonical.quantise_rebar import MetreMap

_MOVEMENT_SQL: str = """
    SELECT m.ID, f.path, f.sha256, f.ppq, f.midi_format, m.title, m.genre, m.time_num, m.time_den,
           m.metre_authority, m.origin_tick, m.key, m.key_authority, m.key_sig
    FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
    WHERE m.preferred = 1 AND w.catalog = ? AND w.catalog_number = ? AND m.ordinal = ?
"""
_ACTUATOR_SQL: str = """
    SELECT a.ordinal, COUNT(n.ID), i.name, MIN(n.bar), MAX(n.bar),
           SUM(CASE WHEN j.note IS NULL THEN 0 ELSE 1 END)
    FROM tActuator a JOIN tNote n ON n.actuator = a.ID
    LEFT JOIN tActuatorInstrument ai ON ai.actuator = a.ID
    LEFT JOIN tInstrument i ON i.ID = ai.instrument
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = ? GROUP BY a.ID ORDER BY a.ordinal
"""
_METRE_SQL: str = "SELECT at_tick, num, den FROM tMovementMetre WHERE movement = ? ORDER BY at_tick"


@dataclass(frozen=True)
class Triple:
    catalog: str
    number: str
    ordinal: int

    def label(self) -> str:
        return f"{self.catalog} {self.number}/{self.ordinal}"


@dataclass(frozen=True)
class ActuatorFacts:
    ordinal: int
    notes: int
    junk: int
    instrument: str | None
    first_bar: int | None
    last_bar: int | None


@dataclass(frozen=True)
class CorpusFacts:
    triple: Triple
    path: str
    sha256: str
    ppq: int
    midi_format: int
    title: str
    genre: str
    metre: tuple[tuple[int, int, int], ...]     # (movement tick, num, den); the first at tick 0
    metre_authority: str
    metre_map: MetreMap
    origin_tick: int
    key: str | None
    key_authority: str
    key_sig: str | None
    actuators: tuple[ActuatorFacts, ...]


def parse_triple(text: str) -> Triple:
    """`BWV:1006:1` -> Triple. The separator is ':' because a catalogue name may hold a space."""
    parts = text.split(":")
    assert len(parts) == 3 and parts[2].isdigit(), (
        f"triple {text!r} must read CATALOG:NUMBER:ORDINAL, e.g. BWV:1006:1")
    return Triple(catalog=parts[0], number=parts[1], ordinal=int(parts[2]))


def open_corpus(path: str) -> sqlite3.Connection:
    """The corpus DB, read-only: this audit never writes it."""
    uri = "file:" + path.replace("\\", "/") + "?mode=ro"
    return sqlite3.connect(uri, uri=True)


def corpus_facts(conn: sqlite3.Connection, triple: Triple) -> CorpusFacts:
    rows = conn.execute(_MOVEMENT_SQL, (triple.catalog, triple.number, triple.ordinal)).fetchall()
    assert len(rows) == 1, (
        f"{triple.label()}: {len(rows)} preferred movements match; the audit needs exactly one "
        "(check the triple against tWork/tMovement, or the preference ruling)")
    (movement_id, path, sha, ppq, midi_format, title, genre, num, den, metre_authority, origin,
     key, key_authority, key_sig) = rows[0]
    changes = ((0, num, den),) if num is not None else ()
    changes += tuple((int(tick) - int(origin), int(n), int(d))
                     for tick, n, d in conn.execute(_METRE_SQL, (movement_id,)))
    actuators = tuple(ActuatorFacts(ordinal=int(o), notes=int(c), junk=int(j), instrument=name,
                                    first_bar=lo, last_bar=hi)
                      for o, c, name, lo, hi, j in conn.execute(_ACTUATOR_SQL, (movement_id,)))
    return CorpusFacts(
        triple=triple, path=str(path), sha256=str(sha), ppq=int(ppq), midi_format=int(midi_format),
        title=str(title), genre=str(genre), metre=changes, metre_authority=str(metre_authority),
        metre_map=movement_metre(conn, movement_id=int(movement_id), ppq=int(ppq)),
        origin_tick=int(origin), key=key, key_authority=str(key_authority), key_sig=key_sig,
        actuators=actuators)
