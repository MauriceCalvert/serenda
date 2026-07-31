"""Decoration tables + views, keyed to the pristine canonical notes.

The retired `analysis/decoration/decoration_schema.py` keyed on `piece` and `voice`;
both are gone. Keys are now `movement` and the ACTUATOR, tables are STRICT like the rest
of the canonical schema, and every row carries a `derivation` stamp so the pass that made
it is nameable (spec principle 3: a judgement carries a stamp). `tNote` is never touched.

THE STREAM IS A FOREIGN KEY, NOT A LABEL. These tables used to key on `stream TEXT`
holding `'<track>:<channel>'`. That pair is elided into `tActuator` at load and DROPPED
(E5/E6), so there is nothing left to spell: `actuator INTEGER REFERENCES tActuator(ID)`
names the same stream and names it in a form the database can constrain. The old TEXT
column could only ever be checked for SHAPE -- a GLOB against `'[0-9]*:[0-9]*'` -- while
the foreign key makes "this row names a real actuator" true by construction.

`tMotion` gains by the same move. Its `stream_pair` was `f"{a}-{b}"`, two identities in
one column, a denormalisation that survived only because a string could hold it. It is now
`actuator_a`/`actuator_b`, each a foreign key, with `CHECK (actuator_a < actuator_b)`
stating the canonical ordering the label used to encode implicitly.

`movement` STAYS on every table, and it is a deliberate DENORMALISATION rather than a key:
`tActuator` already carries the movement, so a decoration row can reach one by two paths --
exactly the two-paths problem the entity model was built to kill. It is kept for the index
below (without it a per-movement read scans the whole table), and because it is a second
path it is GATED rather than trusted: `certify_decoration` checks every row's `movement`
against its actuator's.

`rebuild` DROPs then CREATEs, so the pass is idempotent and separately re-runnable
against an existing corpus -- a decoration change must not cost a re-import of 1,884
sources.

EVERY TABLE IS INDEXED ON `movement`, because every consumer of this layer reads it one
movement at a time (`decorate_read.read_movement`, the Tier-2 passes, the certify gate).
Without the index a single movement's read scans all 2.1M `tNoteDeco` rows, so a loop over
1,226 movements is quadratic -- the layer would be unusable at the exact granularity it was
designed for. The three tables whose PRIMARY KEY already leads with `movement` need no
second index.

BOTH VIEWS SERVE `rawOffset` AS `offset`, because that is the axis the pass itself measured
on (`decorate_rows` reads `rawOffset` and `by_stream` orders by it). The two columns hold the
same value today -- phase 4 writes `Offset = rawOffset` -- but they are documented as the
quantised and un-quantised positions, so a view that served the other one would let a consumer
re-derive neighbours on a different axis than the intervals were computed on the day they
diverge.

THE STRICT VIEW is the operator's "ensure later consumers actually make the decision"
(2026-07-30) in schema form. `tNoteDeco` carries every melodic field plus `mel_doubt`;
`vNoteDecoStrict` WITHHOLDS exactly the three melodic fields whose meaning the doubt
destroys, mirroring how `vNoteStrict` withholds `Duration` for `durationDoubt = 1`.
Choosing the view IS choosing the policy. The Python side refuses a default
(`decorate_read`), so a consumer cannot inherit one by omission either.
"""
from __future__ import annotations

import sqlite3

# Order matters: drop views before their tables, create tables before views.
_TABLES: tuple[tuple[str, str], ...] = (
    ("tNoteDeco",
     "note_id INTEGER PRIMARY KEY REFERENCES tNote(ID) ON DELETE CASCADE, "
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "actuator INTEGER NOT NULL REFERENCES tActuator(ID), "
     "mel_interval INTEGER, leap_or_step TEXT, contour TEXT, mel_doubt INTEGER NOT NULL, "
     "beat_strength REAL, on_beat INTEGER, degree INTEGER, inflection INTEGER, "
     "pitch_class INTEGER, derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tSlice",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "offset REAL NOT NULL, pitchset TEXT NOT NULL, bass_pc INTEGER, n_sounding INTEGER, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tVertical",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "offset REAL NOT NULL, "
     "actuator_hi INTEGER NOT NULL REFERENCES tActuator(ID), "
     "actuator_lo INTEGER NOT NULL REFERENCES tActuator(ID), semitones INTEGER, "
     "interval_class INTEGER, consonance TEXT, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    # No fault columns: `parallel_perfect`/`hidden` were removed 2026-07-30 (#0215).
    # Grading Bach is a category error, and the checker already grades what WE write.
    ("tMotion",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "offset REAL NOT NULL, "
     "actuator_a INTEGER NOT NULL REFERENCES tActuator(ID), "
     "actuator_b INTEGER NOT NULL REFERENCES tActuator(ID), "
     "motion TEXT, into_perfect INTEGER, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID), "
     "CHECK (actuator_a < actuator_b)"),
    ("tStreamSpan",
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "actuator INTEGER NOT NULL REFERENCES tActuator(ID), "
     "ambitus_lo INTEGER, ambitus_hi INTEGER, tessitura_lo INTEGER, tessitura_hi INTEGER, "
     "register TEXT, derivation INTEGER NOT NULL REFERENCES tDerivation(ID), "
     "PRIMARY KEY (movement, actuator)"),
    ("tMovementMetric",
     "movement INTEGER PRIMARY KEY REFERENCES tMovement(ID), n_notes INTEGER, "
     "span_bars INTEGER, note_density REAL, harmonic_density REAL, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tDurHist",
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "actuator INTEGER NOT NULL REFERENCES tActuator(ID), "
     "dur REAL NOT NULL, count INTEGER, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID), "
     "PRIMARY KEY (movement, actuator, dur)"),
    ("tFigureShape",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "actuator INTEGER NOT NULL REFERENCES tActuator(ID), "
     "off_lo REAL, off_hi REAL, shape TEXT, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tSequenceCand",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "actuator INTEGER NOT NULL REFERENCES tActuator(ID), "
     "off_lo REAL, off_hi REAL, transposition INTEGER, period REAL, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
)
# The three fields a doubtful successor makes meaningless. Withheld, never zeroed: a 0
# interval reads as a repeated note, which is a claim, whereas NULL is the refusal.
_WITHHELD: tuple[str, ...] = ("mel_interval", "leap_or_step", "contour")
_KEPT = ("mel_doubt", "beat_strength", "on_beat", "degree", "inflection", "pitch_class")
_STRICT_COLS = ", ".join(
    [f"CASE WHEN d.mel_doubt = 1 THEN NULL ELSE d.{c} END AS {c}" for c in _WITHHELD]
    + [f"d.{c}" for c in _KEPT])
_VIEWS: tuple[tuple[str, str], ...] = (
    # `duration_doubt` rides along because the two doubts are DIFFERENT axes and a consumer
    # may need both: mel_doubt says the melodic successor is not one, durationDoubt says this
    # note's own length is an IOI truncation. Neither view withholds the duration -- that is
    # vNoteStrict's job at the note level -- so the flag is what keeps the served length
    # honest (carry the doubt, force the decision).
    ("vNoteDeco",
     "SELECT d.note_id, d.movement, d.actuator, n.midiNote, n.bar, n.beat, "
     "n.rawOffset AS offset, n.Duration AS duration, n.durationDoubt AS duration_doubt, "
     "d.mel_interval, d.leap_or_step, "
     "d.contour, d.mel_doubt, d.beat_strength, d.on_beat, d.degree, d.inflection, "
     "d.pitch_class FROM tNote n JOIN tNoteDeco d ON d.note_id = n.ID"),
    ("vNoteDecoStrict",
     "SELECT d.note_id, d.movement, d.actuator, n.midiNote, n.bar, n.beat, "
     "n.rawOffset AS offset, n.Duration AS duration, n.durationDoubt AS duration_doubt, "
     f"{_STRICT_COLS} "
     "FROM tNote n JOIN tNoteDeco d ON d.note_id = n.ID"),
)
DECO_TABLES: tuple[str, ...] = tuple(name for name, _ in _TABLES)
DECO_VIEWS: tuple[str, ...] = tuple(name for name, _ in _VIEWS)
# The tables whose PRIMARY KEY does not already lead with `movement`, hence the ones that
# need an explicit index for the per-movement read (see the module docstring).
_MOVEMENT_INDEXED: tuple[str, ...] = ("tNoteDeco", "tSlice", "tVertical", "tMotion",
                                      "tFigureShape", "tSequenceCand")


def rebuild(conn: sqlite3.Connection) -> None:
    """Drop and recreate every decoration table, index + view (idempotent, re-runnable)."""
    for name in DECO_VIEWS:
        conn.execute(f"DROP VIEW IF EXISTS {name}")
    for name in reversed(DECO_TABLES):
        conn.execute(f"DROP TABLE IF EXISTS {name}")
    for name, cols in _TABLES:
        conn.execute(f"CREATE TABLE {name} ({cols}) STRICT")
    for name in _MOVEMENT_INDEXED:
        conn.execute(f"CREATE INDEX i{name}_movement ON {name} (movement)")
    for name, body in _VIEWS:
        conn.execute(f"CREATE VIEW {name} AS {body}")
    conn.commit()


def present_tables(conn: sqlite3.Connection) -> frozenset[str]:
    """Which decoration tables this DB actually carries.

    The layer is written by a SEPARATE pass, so a canonical DB legitimately exists both
    before and after it (that separability is what makes a decoration change cost one pass
    instead of a re-import). Certify therefore has to ASK rather than assume: an absent
    layer is a reported state, a PARTIAL one is a violation, and a present one is checked
    field by field. Returning the set rather than a bool is what lets the gate tell those
    three apart.
    """
    live = {str(name) for (name,) in conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'")}
    return frozenset(live & set(DECO_TABLES))


def deco_stamps(conn: sqlite3.Connection) -> set[int]:
    """Every derivation id the decoration layer's rows carry.

    Lives beside `DECO_TABLES` rather than in either certify half (A007): when
    `certify_decoration` split (#0208) both the derivation CHECK and the report needed it, and
    either half importing from the other would have been a cycle. It is a fact about the
    decoration tables, so it belongs with their roster."""
    return {int(d) for table in DECO_TABLES
            for (d,) in conn.execute(f"SELECT DISTINCT derivation FROM {table}")}
