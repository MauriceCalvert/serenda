"""figure_memory_corpus -- the ONE corpus reader figure memory's M1.0 items share (figure_memory.md sec 2.1).

A population is NAMED (`data/selection/populations.yaml`, never listed in code) and read movement by movement off
`canonical.db` along the foreign-key chain (CLAUDE.md "Musical Analysis"): the preferred movement its catalogue
triple resolves to, every actuator carrying a non-junk note, ordered by the GIVEN `onset_tick`. Positions are
whole notes from the movement's notated start (`tNote.Offset`), bars 1-based and movement-relative (`tNote.bar`),
and every note's place in its bar is asserted to lie inside the bar -- the stored bar clock and the geometry
agree, or the read stops (`nvoice_bar_clock.assert_bar_clock`'s rule; the pilot probe's "off-bar notes dropped"
was 0 in every movement, so nothing is dropped here: a disagreement is a stop).

`Duration` is the inter-onset interval, never notation, and a held note in a polyphonic actuator carries a
truncated one (`duration_doubt`); `gate` is the MIDI release, a sensitivity only. `tActuator.ordinal` is MIDI
order, NOT register. Nothing here splits an actuator: a double stop is one actuator striking two notes.

REFUSALS ARE COUNTED, NEVER SILENT. Two things this reader cannot read as the items need are refused by name when
the caller's registration says so (`refuse`, from `preregistration.yaml` `refusals`), and every refused member is
returned with its reasons:
  * `metre_change` -- the movement carries a `tMovementMetre` row: one bar length is wrong by construction
    (#0204). Reading such a movement WITHOUT registering the refusal is a stop, never a guess;
  * `double_stop` -- an actuator strikes more than one note at one onset (`analysis.proof.corpus_check`'s
    simultaneity, per actuator). Without the refusal the notes are read as they are, and each actuator reports
    its count (`double_stops`, `widest`), so an item states what it read.
A member absent from the corpus stops the read (`resolve`, naming it): the population no longer reproduces.

`harmony` is the movement's `tHarmony` windows (present in canonical.db: beat windows, method
`beatwindow+keyarea`), through `nvoice_chord_window`, which refuses a stale layer.
"""
from __future__ import annotations

import sqlite3
from collections import Counter
from dataclasses import dataclass
from typing import Collection

from nvoice_chord_window import ChordWindow, chord_windows
from nvoice_movement_key import MovementKey, resolve
from nvoice_settings import EPS, QUARTERS_PER_WHOLE, population

REFUSE_METRE_CHANGE = "metre_change"
REFUSE_DOUBLE_STOP = "double_stop"
REFUSALS = (REFUSE_METRE_CHANGE, REFUSE_DOUBLE_STOP)
_MOVEMENT_SQL = ("SELECT m.time_num, m.time_den, f.ppq, (SELECT COUNT(*) FROM tMovementMetre mm WHERE "
                 "mm.movement = m.ID) FROM tMovement m JOIN tFile f ON f.ID = m.file WHERE m.ID = ?")
_NOTE_SQL = ("SELECT a.ordinal, n.onset_tick, n.release_tick, n.Offset, n.bar, n.midiNote, n.Duration, "
             "n.durationDoubt FROM tNote n JOIN tActuator a ON a.ID = n.actuator WHERE a.movement = ? AND NOT "
             "EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = n.ID) ORDER BY n.onset_tick, n.midiNote, a.ordinal")


@dataclass(frozen=True)
class FmNote:
    """One sounding note. Positions in whole notes from the movement's notated start."""
    actuator: int           # tActuator.ordinal: MIDI order, NOT register
    onset_tick: int         # the given order key
    offset: float           # tNote.Offset
    bar: int                # 1-based, movement-relative
    in_bar: float           # offset - (bar - 1) * bar_len, inside [0, bar_len)
    midi: int
    duration: float         # the inter-onset interval, never notation
    duration_doubt: bool    # a held note truncated by its actuator's next onset
    gate: float             # the MIDI gate (release - onset), a sensitivity only


@dataclass(frozen=True)
class FmActuator:
    ordinal: int
    notes: tuple[FmNote, ...]    # by onset_tick, then midi
    double_stops: int            # onsets at which it strikes more than one note
    widest: int                  # the most notes it strikes at one onset


@dataclass(frozen=True)
class FmMovement:
    key: MovementKey
    movement_id: int
    metre: tuple[int, int]
    bar_len: float               # whole notes
    n_bars: int                  # MAX(tNote.bar)
    actuators: tuple[FmActuator, ...]    # by ordinal

    @property
    def notes(self) -> tuple[FmNote, ...]:
        """Every actuator merged, by onset_tick, then midi (the pilot probe's own order)."""
        return tuple(sorted((n for a in self.actuators for n in a.notes), key=lambda n: (n.onset_tick, n.midi)))


@dataclass(frozen=True)
class Refused:
    key: MovementKey
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class PopulationRead:
    name: str
    refusing: tuple[str, ...]            # the refusals this reading applied
    movements: tuple[FmMovement, ...]    # read, in the population's member order
    refused: tuple[Refused, ...]         # counted, never dropped silently

    def counts(self) -> dict[str, object]:
        """The artefact's refusal record: members, read, refused, and each refused movement with its reasons."""
        return {"members": len(self.movements) + len(self.refused), "read": len(self.movements),
                "refusing": list(self.refusing), "refused": [{"movement": r.key.as_triple(), "reasons": list(r.reasons)}
                                                             for r in self.refused]}


_Row = tuple[int, int, int, float, int, int, float, int]   # _NOTE_SQL's columns, in order


def _note(key: MovementKey, row: _Row, bar_len: float, whole: int) -> FmNote:
    ordinal, onset, release, offset, bar, midi, duration, doubt = row
    assert None not in (offset, bar, duration, doubt), (
        f"{key.label}: a note at tick {onset} carries a NULL Offset, bar, Duration or durationDoubt -- the corpus's "
        f"quantise pass did not run on it. Rebuild canonical.db (tools\\corpus\\build_canonical.cmd)")
    in_bar = float(offset) - (int(bar) - 1) * bar_len
    assert -EPS <= in_bar < bar_len - EPS, (
        f"{key.label}: the note at Offset {offset} is stored in bar {bar}, outside that bar at {bar_len} whole notes a "
        f"bar -- the two bar clocks disagree. Fix the grid at source (analysis.io.canonical_grid), never re-index")
    return FmNote(actuator=int(ordinal), onset_tick=int(onset), offset=float(offset), bar=int(bar), in_bar=in_bar,
                  midi=int(midi), duration=float(duration), duration_doubt=bool(doubt),
                  gate=(int(release) - int(onset)) / whole)


def _strikes(rows: list[_Row]) -> dict[int, tuple[int, int]]:
    """Per actuator ordinal: (onsets struck with more than one note, the most notes at one onset). Read off the
    raw rows, so a movement refused before its bars are read still states its double stops."""
    per_onset = Counter((int(r[0]), int(r[1])) for r in rows)
    ordinals = sorted({ordinal for ordinal, _ in per_onset})
    return {o: (sum(1 for (a, _), c in per_onset.items() if a == o and c > 1),
                max(c for (a, _), c in per_onset.items() if a == o)) for o in ordinals}


def _reasons(changes: int, strikes: dict[int, tuple[int, int]], refuse: Collection[str]) -> tuple[str, ...]:
    metre = [f"{REFUSE_METRE_CHANGE}: {changes} tMovementMetre row(s)"] if changes and REFUSE_METRE_CHANGE in refuse else []
    doubled = [f"actuator {o} strikes {n} onset(s) doubled, widest {w}" for o, (n, w) in strikes.items() if n]
    stops = [f"{REFUSE_DOUBLE_STOP}: " + "; ".join(doubled)] if doubled and REFUSE_DOUBLE_STOP in refuse else []
    return tuple(metre + stops)


def read_movement(conn: sqlite3.Connection, key: MovementKey, *, refuse: Collection[str]) -> FmMovement | Refused:
    """One movement, read, or refused by name under the registered `refuse` (module docstring)."""
    movement_id = resolve(conn, [key])[key]
    num, den, ppq, changes = conn.execute(_MOVEMENT_SQL, (movement_id,)).fetchone()
    assert num is not None and den is not None, (
        f"{key.label}: the corpus states no metre, so nothing here can be read in bars. The population's family "
        f"refuses an unbarred member: re-derive it (tools\\research\\nvoice_corpus.py)")
    assert not changes or REFUSE_METRE_CHANGE in refuse, (
        f"{key.label}: {changes} tMovementMetre row(s), so one bar length is wrong by construction. Register "
        f"`{REFUSE_METRE_CHANGE}` for this population's reading in preregistration.yaml `refusals`")
    bar_len = int(num) / int(den)
    whole = QUARTERS_PER_WHOLE * int(ppq)
    rows = conn.execute(_NOTE_SQL, (movement_id,)).fetchall()
    assert rows, f"{key.label}: no non-junk note under any actuator"
    strikes = _strikes(rows)
    reasons = _reasons(int(changes), strikes, refuse)
    if reasons:
        return Refused(key=key, reasons=reasons)
    notes = [_note(key, r, bar_len, whole) for r in rows]
    actuators = tuple(FmActuator(ordinal=o, notes=tuple(n for n in notes if n.actuator == o),
                                 double_stops=strikes[o][0], widest=strikes[o][1]) for o in strikes)
    return FmMovement(key=key, movement_id=movement_id, metre=(int(num), int(den)), bar_len=bar_len,
                      n_bars=max(n.bar for n in notes), actuators=actuators)


def read_population(conn: sqlite3.Connection, name: str, *, refuse: Collection[str]) -> PopulationRead:
    """A NAMED population, every member read or refused-and-counted, in the file's member order."""
    unknown = sorted(set(refuse) - set(REFUSALS))
    assert not unknown, f"read_population({name}): refusals {unknown} are not implemented; this reader has {list(REFUSALS)}"
    got = [read_movement(conn, key, refuse=refuse) for key in population(name).members]
    return PopulationRead(name=name, refusing=tuple(r for r in REFUSALS if r in refuse),
                          movements=tuple(m for m in got if isinstance(m, FmMovement)),
                          refused=tuple(m for m in got if isinstance(m, Refused)))


def harmony(conn: sqlite3.Connection, db_path: str, movement: FmMovement) -> tuple[ChordWindow, ...]:
    """The movement's tHarmony windows (onset/end in whole notes), refused when the layer is stale."""
    return chord_windows(conn, db_path, movement.movement_id)
