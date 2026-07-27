"""Rewrite ``tNote.Duration`` from the recovered score durations (requantisation spec D8/D9).
Part of Phase 6 (hygiene), after ``requantise`` -- the recovery reads ``Offset``'s own axis.

Whole-piece with a doubt budget (D9): a piece whose questionable-note share exceeds
``DOUBT_BUDGET`` keeps the binary-ladder ``Duration`` it arrived with, untouched; at or below
it, the whole column is rewritten. No piece is ever part-old and part-new. Every rewritten
note carries ``durationDoubt`` (1 = the recovery was a guess that did not check out), so the
residue is declared rather than hidden -- the status quo is not clean but *uniformly wrong
and unmarked* (spec S2.2), so a consumer ignoring the flag is no worse off than before.

Pieces already skipped for the offset axis (``SKIP_META``) are skipped here too: their
onsets are not trustworthy, and this recovery is built on onsets.
"""
from __future__ import annotations

import collections
import sqlite3

from tools.bach_clean import duration_recover
from tools.bach_clean.constants import DOUBT_BUDGET, SKIP_META, TIMING_EPS


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Recover durations for every eligible piece within the doubt budget. Returns counts."""
    marks = ",".join("?" * len(SKIP_META))
    skip = {int(p) for (p,) in conn.execute(
        f"SELECT DISTINCT piece FROM tMeta WHERE type IN ({marks})", SKIP_META)}
    report = {"durations_rewritten": 0, "durations_over_budget": 0,
              "durations_skipped": len(skip), "duration_doubt_notes": 0}
    for (pid,) in conn.execute("SELECT ID FROM tPiece").fetchall():
        if pid not in skip:
            _piece(conn, pid, report)
    conn.commit()
    return report


def _piece(conn: sqlite3.Connection, pid: int, report: dict[str, int]) -> None:
    by_voice: dict[str | None, list[tuple[int, float, float]]] = collections.defaultdict(list)
    for nid, voice, offset, gate in conn.execute(
            "SELECT n.ID, n.voice, n.Offset, n.rawDuration FROM tNote n JOIN tTrack t ON "
            "n.track = t.ID WHERE t.piece = ? ORDER BY n.Offset, n.midiNote", (pid,)):
        by_voice[voice].append((int(nid), float(offset), float(gate)))
    if not by_voice:
        return
    ids = [[nid for nid, _, _ in seq] for seq in by_voice.values()]
    seqs = [[(off, gate) for _, off, gate in seq] for seq in by_voice.values()]
    got = duration_recover.recover_piece(seqs, TIMING_EPS)
    flat = [r for voice in got for r in voice]
    doubt = sum(r.doubt for r in flat)
    if doubt > DOUBT_BUDGET * len(flat):
        report["durations_over_budget"] += 1     # left on the binary ladder, untouched (D9)
        return
    updates = [(r.duration, int(r.doubt), nid)
               for vids, voice in zip(ids, got) for nid, r in zip(vids, voice)]
    conn.executemany("UPDATE tNote SET Duration = ?, durationDoubt = ? WHERE ID = ?", updates)
    report["durations_rewritten"] += 1
    report["duration_doubt_notes"] += doubt
