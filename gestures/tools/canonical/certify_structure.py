"""Invariants 2, 7, 8 -- partition, window sanity, voice locality (spec S10).

Notes inside no window and sources with no encodings are LEGAL and reported (S10.2):
a total-coverage gate would force windows to be invented over interstitial noise and
works to be invented for unidentifiable sources -- data laundered to satisfy an
invariant, the S0 sin with a green light on it.
"""
from __future__ import annotations

import sqlite3

from tools.canonical.canonical_dbio import window_notes
from tools.canonical.certify_types import Violation


def check_partition(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    found: list[Violation] = []
    reports: list[str] = []
    unassigned_total, sourceless = 0, 0
    for source_id, path in conn.execute(
            "SELECT ID, path FROM tSource ORDER BY ID").fetchall():
        windows = conn.execute(
            "SELECT ID, tick_lo, tick_hi, notes FROM tEncoding WHERE source = ? "
            "ORDER BY tick_lo", (int(source_id),)).fetchall()
        if not windows:
            sourceless += 1
            continue
        found += _overlaps(windows=windows, path=str(path))
        covered = 0
        for enc_id, lo, hi, stored in windows:
            actual = len(window_notes(conn, source_id=int(source_id),
                                      tick_lo=int(lo), tick_hi=int(hi)))
            covered += actual
            if actual != int(stored):
                found.append(Violation(invariant=2, subject=f"encoding {enc_id}",
                                       message=(
                    f"stores notes = {stored} but its window holds {actual}")))
        total = conn.execute(
            "SELECT COUNT(*) FROM tNote n JOIN tTrack t ON n.track = t.ID "
            "WHERE t.source = ?", (int(source_id),)).fetchone()[0]
        unassigned_total += max(int(total) - covered, 0)
    reports.append(f"unassigned notes (outside every window): {unassigned_total}")
    reports.append(f"sources with no encoding (unidentified/unsegmented): {sourceless}")
    return found, reports


def _overlaps(*, windows: list, path: str) -> list[Violation]:
    found = []
    for first, second in zip(windows, windows[1:]):
        if int(second[1]) < int(first[2]):
            found.append(Violation(invariant=2, subject=path, message=(
                f"encodings {first[0]} [{first[1]}, {first[2]}) and {second[0]} "
                f"[{second[1]}, {second[2]}) overlap -- a note would belong to two "
                f"movements")))
    return found


def check_windows(conn: sqlite3.Connection) -> list[Violation]:
    found = [Violation(invariant=7, subject=f"encoding {r[0]}", message=(
        f"window [{r[1]}, {r[2]}) is empty or inverted"))
        for r in conn.execute(
            "SELECT ID, tick_lo, tick_hi FROM tEncoding WHERE tick_lo >= tick_hi "
            "OR tick_lo < 0")]
    for enc_id, source_id, tick_hi in conn.execute(
            "SELECT ID, source, tick_hi FROM tEncoding ORDER BY ID"):
        limit = _source_limit(conn, source_id=int(source_id))
        if int(tick_hi) > limit:
            found.append(Violation(invariant=7, subject=f"encoding {enc_id}",
                                   message=(
                f"tick_hi {tick_hi} exceeds the source's last stored tick + 1 "
                f"({limit})")))
    return found


def _source_limit(conn: sqlite3.Connection, *, source_id: int) -> int:
    greatest = int(conn.execute(
        "SELECT COALESCE(MAX(n.release_tick), 0) FROM tNote n "
        "JOIN tTrack t ON n.track = t.ID WHERE t.source = ?",
        (source_id,)).fetchone()[0])
    for table in ("tTempo", "tTimeSignature", "tKeySignature", "tEvent"):
        value = conn.execute(
            f"SELECT COALESCE(MAX(x.at_tick), 0) FROM {table} x "
            f"JOIN tTrack t ON x.track = t.ID WHERE t.source = ?",
            (source_id,)).fetchone()[0]
        greatest = max(greatest, int(value))
    return greatest + 1


def check_voice_locality(conn: sqlite3.Connection) -> list[Violation]:
    """A note's voice must belong to an encoding whose window contains it."""
    return [Violation(invariant=8, subject=f"note {r[0]}", message=(
        f"is assigned voice {r[1]}, whose encoding {r[2]} does not contain it"))
        for r in conn.execute(
            "SELECT n.ID, v.ID, e.ID FROM tNote n "
            "JOIN tVoice v ON n.voice = v.ID "
            "JOIN tEncoding e ON v.encoding = e.ID "
            "JOIN tTrack t ON n.track = t.ID "
            "WHERE n.voice IS NOT NULL AND (e.source != t.source "
            "OR n.onset_tick < e.tick_lo OR n.onset_tick >= e.tick_hi)")]
