"""Falsifiable tests for tools.corpus_normalise (tempo default + empty-track drop).

Builds a tiny throwaway DB (a real DatabaseManager over a temp file), seeds a
tempo gap and an empty track, and asserts the pass fixes exactly those and
nothing else. Remove either mutation and its assertion fails.
"""
import sqlite3

from vendor.barok.datalayer.db import DatabaseManager
from corpus.tools.corpus_normalise import (
    DEFAULT_TEMPO_BPM,
    default_missing_tempo,
    drop_empty_tracks,
    normalise_corpus,
)

_SCHEMA = (
    "CREATE TABLE tPiece (ID INTEGER PRIMARY KEY);"
    "CREATE TABLE tMeta (ID INTEGER PRIMARY KEY, piece INTEGER, type TEXT, value);"
    "CREATE TABLE tTrack (ID INTEGER PRIMARY KEY, piece INTEGER);"
    "CREATE TABLE tNote (ID INTEGER PRIMARY KEY, track INTEGER);"
)


def _seed(path: str) -> None:
    # piece 1: has tempo 120 + a track with a note.
    # piece 2: no tempo, a track with a note, and an empty track (no notes).
    con = sqlite3.connect(path)
    con.executescript(_SCHEMA)
    con.executescript(
        "INSERT INTO tPiece (ID) VALUES (1), (2);"
        "INSERT INTO tMeta (piece, type, value) VALUES (1, 'tempo', 120);"
        "INSERT INTO tTrack (ID, piece) VALUES (10, 1), (20, 2), (21, 2);"
        "INSERT INTO tNote (ID, track) VALUES (100, 10), (200, 20);"
    )
    con.commit()
    con.close()


def _db(tmp_path) -> DatabaseManager:
    path = str(tmp_path / "mini.db")
    _seed(path)
    return DatabaseManager(path)


def check_normalise_defaults_tempo_and_drops_empty_track(tmp_path) -> None:
    db = _db(tmp_path)
    normalise_corpus(db)
    tempos = {r["piece"]: r["value"]
              for r in db.select("SELECT piece, value FROM tMeta WHERE type = 'tempo'")}
    assert tempos[1] == 120, tempos                 # existing tempo untouched
    assert tempos[2] == DEFAULT_TEMPO_BPM, tempos    # missing tempo defaulted to 99
    track_ids = {r["ID"] for r in db.select("SELECT ID FROM tTrack")}
    assert track_ids == {10, 20}, track_ids          # empty track 21 dropped, rest kept


def check_drop_empty_tracks_removes_only_noteless(tmp_path) -> None:
    db = _db(tmp_path)
    assert drop_empty_tracks(db) == 1                # exactly the one empty track


def check_normalise_is_idempotent(tmp_path) -> None:
    db = _db(tmp_path)
    normalise_corpus(db)
    assert default_missing_tempo(db) == 0            # nothing left to default
    assert drop_empty_tracks(db) == 0                # nothing left to drop
