"""Load a composer REGION -- the gesture vectors of its two-voice pieces (D1).

A per-composer corpus DB (gestures/corpus/<composer>.db) IS one composer's region
(the "analysis on the DB" ruling). Each two-track piece (vPiece.Tracks == 2) is
reduced to the 29-d gesture vector in its INFERRED key (vPiece.InferPitch, the
sanctioned tonic -- not the notated keypitch the prototype used). Pieces that are
not a clean two-voice texture are dropped.

Notes load in ONE bulk query, NOT the per-piece corpus_reader.load_piece: that runs
a windowed query per piece (~7s each on these unindexed corpus DBs -- an hour per
region). The feature reduction groups by track and onset itself, so this read is
order-agnostic and needs no window. Read-only; nothing here writes the DB.
"""

import random
import sqlite3

from analysis.io.corpus_reader import Row, open_ro
from analysis.gesture.gesture_features import feature_vector

# vPiece.InferPitch is a sharp pitch-class name (confirmed on bach.db: C..B, no
# flats), so a 12-entry map is exhaustive; an unknown value skips the piece.
_PITCH_CLASS: dict[str, int] = {
    "C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5,
    "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11,
}
_TWO_VOICE: int = 2
_NOTES_SQL: str = (
    "SELECT t.piece, n.Offset, n.midiNote, n.Duration, n.track, n.bar, n.beat "
    "FROM tNote n JOIN tTrack t ON n.track = t.ID "
    "WHERE t.piece IN (SELECT ID FROM vPiece WHERE Tracks = ?)"
)


def piece_tonics(conn: sqlite3.Connection) -> dict[int, int]:
    """{piece_id: tonic_pc} for every two-track piece with a readable inferred key.
    Shared by the ruler (load_region) and the miner (gesture_mine)."""
    rows = conn.execute(
        "SELECT ID, InferPitch FROM vPiece WHERE Tracks = ?", (_TWO_VOICE,)).fetchall()
    return {pid: _PITCH_CLASS[str(p)] for pid, p in rows if str(p) in _PITCH_CLASS}


def piece_notes(conn: sqlite3.Connection) -> dict[int, list[Row]]:
    """Every two-track piece's notes as {piece_id: [Row, ...]}, in ONE bulk query.
    Shared by the ruler and the miner."""
    out: dict[int, list[Row]] = {}
    for pid, off, midi, dur, track, bar, beat in conn.execute(_NOTES_SQL, (_TWO_VOICE,)):
        out.setdefault(pid, []).append(
            Row(offset=off, midi=midi, duration=dur, track=str(track),
                bar=bar, beat=beat, pitch=""))
    return out


def load_region(db_path: str, rng: random.Random | None = None) -> list[list[float]]:
    """The composer's region: the 29-d gesture vector of every clean two-voice
    piece in ``db_path`` (``rng`` given => contour-scrambled, the order control)."""
    conn = open_ro(db_path)
    tonics = piece_tonics(conn)
    notes = piece_notes(conn)
    conn.close()
    region: list[list[float]] = []
    for pid, tonic in tonics.items():
        vector = feature_vector(notes.get(pid, []), tonic, rng)
        if vector is not None:
            region.append(vector)
    return region
