"""Tier-1 decoration schema -- parallel tables + views keyed to the pristine notes
(spec S1 storage decisions). ``rebuild`` DROPs then CREATEs them all, so the decorator
is idempotent / re-runnable. ``tNote`` is never touched.
"""
from __future__ import annotations

import sqlite3

# order matters: drop views before the tables they read; create tables before views.
_TABLES: tuple[tuple[str, str], ...] = (
    ("tNoteDeco",
     "note_id INTEGER PRIMARY KEY REFERENCES tNote(ID) ON DELETE CASCADE, "
     "piece INTEGER NOT NULL, voice TEXT, mel_interval INTEGER, leap_or_step TEXT, "
     "contour TEXT, beat_strength REAL, on_beat INTEGER, degree INTEGER, "
     "inflection INTEGER, pitch_class INTEGER"),
    ("tSlice",
     "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, offset REAL NOT NULL, "
     "pitchset TEXT NOT NULL, bass_pc INTEGER, n_sounding INTEGER"),
    ("tVertical",
     "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, offset REAL NOT NULL, "
     "voice_hi TEXT, voice_lo TEXT, semitones INTEGER, interval_class INTEGER, "
     "consonance TEXT"),
    ("tMotion",
     "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, offset REAL NOT NULL, "
     "voice_pair TEXT, motion TEXT, into_perfect INTEGER, parallel_perfect INTEGER, "
     "hidden INTEGER"),
    ("tVoiceSpan",
     "piece INTEGER NOT NULL, voice TEXT NOT NULL, ambitus_lo INTEGER, "
     "ambitus_hi INTEGER, tessitura_lo INTEGER, tessitura_hi INTEGER, register TEXT, "
     "PRIMARY KEY (piece, voice)"),
    ("tPieceMetric",
     "piece INTEGER PRIMARY KEY, n_notes INTEGER, span_bars INTEGER, "
     "note_density REAL, harmonic_density REAL"),
    ("tDurHist",
     "piece INTEGER NOT NULL, voice TEXT NOT NULL, dur REAL NOT NULL, count INTEGER, "
     "PRIMARY KEY (piece, voice, dur)"),
    ("tFigureShape",
     "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, voice TEXT, off_lo REAL, "
     "off_hi REAL, shape TEXT"),
    ("tSequenceCand",
     "id INTEGER PRIMARY KEY, piece INTEGER NOT NULL, voice TEXT, off_lo REAL, "
     "off_hi REAL, transposition INTEGER, period REAL"),
)
_VIEWS: tuple[tuple[str, str], ...] = (
    ("vSlice", "SELECT piece, offset, pitchset, bass_pc, n_sounding FROM tSlice"),
    ("vNoteDeco",
     "SELECT n.ID AS note_id, d.piece, d.voice, n.midiNote, n.bar, n.beat, "
     "n.Offset AS offset, n.Duration AS duration, d.mel_interval, d.leap_or_step, "
     "d.contour, d.beat_strength, d.on_beat, d.degree, d.inflection, d.pitch_class "
     "FROM tNote n JOIN tNoteDeco d ON d.note_id = n.ID"),
)
DECO_TABLES: tuple[str, ...] = tuple(name for name, _ in _TABLES)


def rebuild(conn: sqlite3.Connection) -> None:
    """Drop and recreate every decoration table + view (idempotent)."""
    for name, _ in _VIEWS:
        conn.execute(f"DROP VIEW IF EXISTS {name}")
    for name in reversed(DECO_TABLES):
        conn.execute(f"DROP TABLE IF EXISTS {name}")
    for name, cols in _TABLES:
        conn.execute(f"CREATE TABLE {name} ({cols})")
    for name, body in _VIEWS:
        conn.execute(f"CREATE VIEW {name} AS {body}")
    conn.commit()
