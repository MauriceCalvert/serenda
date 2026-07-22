"""Phase 4 -- Voice. Rank each surviving piece's tracks by mean MIDI and write the
S/A/T/B label onto every note (spec S4). Runs after Phase 3 so split movements are
voiced as their own pieces.

Iterates the *current* DB (not the plans -- split created new piece ids). A movement
whose track count fell outside 2-4 (a voice that rests through the whole movement)
cannot be SATB-labelled by count; it is left unvoiced and reported as an anomaly for
the certify pass rather than silently mislabelled.
"""
from __future__ import annotations

import collections
import sqlite3

from tools.bach_clean.constants import MAX_TRACKS, MIN_TRACKS
from tools.bach_clean.voice import TrackStat, label_tracks


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Write ``tNote.voice`` for every voiceable piece; return {'voiced','anomaly'}."""
    by_piece: dict[int, list[TrackStat]] = collections.defaultdict(list)
    for pid, tid, mean, lo in conn.execute(
            "SELECT t.piece, t.ID, AVG(n.midiNote), MIN(n.midiNote) "
            "FROM tTrack t JOIN tNote n ON n.track = t.ID GROUP BY t.ID"):
        by_piece[pid].append(TrackStat(track_id=tid, mean_pitch=float(mean), min_pitch=int(lo)))
    report = collections.Counter()
    for pid, stats in by_piece.items():
        if not (MIN_TRACKS <= len(stats) <= MAX_TRACKS):
            report["anomaly"] += 1
            continue
        for tid, label in label_tracks(stats).items():
            conn.execute("UPDATE tNote SET voice = ? WHERE track = ?", (label, tid))
        report["voiced"] += 1
    conn.commit()
    return dict(report)
