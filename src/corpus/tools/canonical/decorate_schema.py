"""Decoration tables + views, keyed to the pristine canonical notes.

The retired `analysis/decoration/decoration_schema.py` keyed on `piece` and `voice`;
both are gone. Keys are now `movement` and the `(track, channel)` STREAM, tables are
STRICT like the rest of the canonical schema, and every row carries a `derivation` stamp
so the pass that made it is nameable (spec principle 3: a judgement carries a stamp).
`tNote` is never touched.

`rebuild` DROPs then CREATEs, so the pass is idempotent and separately re-runnable
against an existing corpus -- a decoration change must not cost a re-import of 1,884
sources.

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
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), stream TEXT NOT NULL, "
     "mel_interval INTEGER, leap_or_step TEXT, contour TEXT, mel_doubt INTEGER NOT NULL, "
     "beat_strength REAL, on_beat INTEGER, degree INTEGER, inflection INTEGER, "
     "pitch_class INTEGER, derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tSlice",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "offset REAL NOT NULL, pitchset TEXT NOT NULL, bass_pc INTEGER, n_sounding INTEGER, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tVertical",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "offset REAL NOT NULL, stream_hi TEXT, stream_lo TEXT, semitones INTEGER, "
     "interval_class INTEGER, consonance TEXT, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    # No fault columns: `parallel_perfect`/`hidden` were removed 2026-07-30 (#0215).
    # Grading Bach is a category error, and the checker already grades what WE write.
    ("tMotion",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "offset REAL NOT NULL, stream_pair TEXT, motion TEXT, into_perfect INTEGER, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tStreamSpan",
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), stream TEXT NOT NULL, "
     "ambitus_lo INTEGER, ambitus_hi INTEGER, tessitura_lo INTEGER, tessitura_hi INTEGER, "
     "register TEXT, derivation INTEGER NOT NULL REFERENCES tDerivation(ID), "
     "PRIMARY KEY (movement, stream)"),
    ("tMovementMetric",
     "movement INTEGER PRIMARY KEY REFERENCES tMovement(ID), n_notes INTEGER, "
     "span_bars INTEGER, note_density REAL, harmonic_density REAL, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tDurHist",
     "movement INTEGER NOT NULL REFERENCES tMovement(ID), stream TEXT NOT NULL, "
     "dur REAL NOT NULL, count INTEGER, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID), "
     "PRIMARY KEY (movement, stream, dur)"),
    ("tFigureShape",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "stream TEXT, off_lo REAL, off_hi REAL, shape TEXT, "
     "derivation INTEGER NOT NULL REFERENCES tDerivation(ID)"),
    ("tSequenceCand",
     "ID INTEGER PRIMARY KEY, movement INTEGER NOT NULL REFERENCES tMovement(ID), "
     "stream TEXT, off_lo REAL, off_hi REAL, transposition INTEGER, period REAL, "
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
    ("vNoteDeco",
     "SELECT d.note_id, d.movement, d.stream, n.midiNote, n.bar, n.beat, "
     "n.Offset AS offset, n.Duration AS duration, d.mel_interval, d.leap_or_step, "
     "d.contour, d.mel_doubt, d.beat_strength, d.on_beat, d.degree, d.inflection, "
     "d.pitch_class FROM tNote n JOIN tNoteDeco d ON d.note_id = n.ID"),
    ("vNoteDecoStrict",
     "SELECT d.note_id, d.movement, d.stream, n.midiNote, n.bar, n.beat, "
     f"n.Offset AS offset, n.Duration AS duration, {_STRICT_COLS} "
     "FROM tNote n JOIN tNoteDeco d ON d.note_id = n.ID"),
)
DECO_TABLES: tuple[str, ...] = tuple(name for name, _ in _TABLES)
DECO_VIEWS: tuple[str, ...] = tuple(name for name, _ in _VIEWS)


def rebuild(conn: sqlite3.Connection) -> None:
    """Drop and recreate every decoration table + view (idempotent, re-runnable)."""
    for name in DECO_VIEWS:
        conn.execute(f"DROP VIEW IF EXISTS {name}")
    for name in reversed(DECO_TABLES):
        conn.execute(f"DROP TABLE IF EXISTS {name}")
    for name, cols in _TABLES:
        conn.execute(f"CREATE TABLE {name} ({cols}) STRICT")
    for name, body in _VIEWS:
        conn.execute(f"CREATE VIEW {name} AS {body}")
    conn.commit()
