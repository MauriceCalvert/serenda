"""Recompute ``tNote.bar`` AND ``tNote.beat`` from the reliable ``Offset`` + the authoritative
per-change metre (``tTimeSignature``, populated from the source MIDI -- #0189). A note's bar
accumulates the full bars of every EARLIER metre segment plus its position within its own
segment, so a piece that changes metre (or opens with a pickup) is barred correctly; its beat
is its position INSIDE that bar. Metre changes are assumed to fall on bar boundaries (they do
in the source scores). Deterministic. Pieces whose metre could not be read from MIDI are
flagged ``bar_unreliable`` by the populate step (``midi_populate``), not here.

``beat`` joined ``bar`` here for #0194. It was previously carried through from the upstream
bach.db extractor, which derived it from the old whole-piece metre -- the very defect a17dc76
and 67a01a3 fixed for ``bar`` -- so after a clean build ``bar`` was correct and ``beat`` might
not be, for the same note. Both now come off the same segment arithmetic, so they cannot
disagree.

CONVENTION (measured over 120 pieces of bach_clean.db before implementing, not assumed):
``beat`` is 1-BASED and expressed in the metre's DENOMINATOR units, i.e.
``1 + offset_in_bar * denominator``. The minimum beat was 1.0 in every piece sampled, and
d(beat)/d(Offset) within a bar was exactly the denominator (2/4/8/16) for 98.6% of bars. The
residue was the stale-beat defect itself: notes a bar apart carrying the same beat.
"""
from __future__ import annotations

import bisect
import sqlite3

_EPS = 1e-6
# Beat is stored to this many decimals. The arithmetic is float, so a bar boundary can land
# at -3e-7 instead of 0; rounding at the precision real note values need (a 1/64 in 16/16 is
# still only 4 decimals) keeps 1.75 from being written as 1.7500000000000002.
_BEAT_DP = 6


def run(conn: sqlite3.Connection) -> dict[str, int]:
    """Rebar every piece from its per-change ``tTimeSignature`` segments. Returns counts."""
    report = {"rebarred": 0, "notes_fixed": 0, "beats_fixed": 0}
    for (pid,) in conn.execute("SELECT ID FROM tPiece").fetchall():
        _rebar_piece(conn, pid, report)
    conn.commit()
    return report


def _rebar_piece(conn: sqlite3.Connection, pid: int, report: dict[str, int]) -> None:
    segs = conn.execute("SELECT onset, numerator, denominator FROM tTimeSignature "
                        "WHERE piece = ? ORDER BY onset", (pid,)).fetchall()
    rows = conn.execute("SELECT n.ID, n.Offset, n.bar, n.beat FROM tNote n JOIN tTrack t ON "
                        "n.track = t.ID WHERE t.piece = ?", (pid,)).fetchall()
    if not segs or not rows:
        return
    onsets = [float(o) for o, _, _ in segs]
    cum = _cumulative(segs)
    updates = []
    for nid, off, old_bar, old_beat in rows:
        bar, beat = _bar_beat_at(float(off), segs, onsets, cum)
        report["notes_fixed"] += bar != old_bar
        report["beats_fixed"] += old_beat is None or abs(beat - float(old_beat)) > _EPS
        updates.append((bar, beat, nid))
    conn.executemany("UPDATE tNote SET bar = ?, beat = ? WHERE ID = ?", updates)
    report["rebarred"] += 1


def _cumulative(segs: list) -> list[int]:
    """Bars completed before each segment (metre changes fall on bar boundaries)."""
    cum = [0]
    for k in range(len(segs) - 1):
        bar_len = segs[k][1] / segs[k][2]
        cum.append(cum[-1] + round((segs[k + 1][0] - segs[k][0]) / bar_len))
    return cum


def _bar_beat_at(offset: float, segs: list, onsets: list, cum: list) -> tuple[int, float]:
    """(bar, beat) for one offset. Beat is 1-based in the segment's denominator units."""
    i = max(bisect.bisect_right(onsets, offset + _EPS) - 1, 0)
    _, num, den = segs[i]
    bar_len = num / den
    rel = offset - segs[i][0]
    bars_in = int(rel / bar_len + _EPS)
    beat = 1.0 + round((rel - bars_in * bar_len) * den, _BEAT_DP)
    assert 1.0 <= beat < 1.0 + num + _EPS, (
        f"beat {beat} outside bar 1..{num} for offset {offset} in a {num}/{den} segment "
        f"starting at {segs[i][0]} -- the segment arithmetic disagrees with itself, which "
        f"means a metre change did NOT fall on a bar boundary (rebar assumes it does)."
    )
    return cum[i] + bars_in + 1, beat
