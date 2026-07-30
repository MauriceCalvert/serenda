"""Invariants 2 and 7 -- partition and window sanity (spec S10).

Invariant 8 (voice locality) is RETIRED, not renumbered: there is no tVoice to be
local to (spec S4, excision 2026-07-29). Its number is not reused -- code and specs
cite invariants by number, so a reused 8 would silently re-point every citation.

Notes inside no window and sources with no encodings are LEGAL and reported (S10.2):
a total-coverage gate would force windows to be invented over interstitial noise and
works to be invented for unidentifiable sources -- data laundered to satisfy an
invariant, the S0 sin with a green light on it.

Legal, but not FREE: a source with no encoding must carry a declared
tSource.segment_reject naming the rule that refused it, exactly as invariant 1
requires a file absent from the corpus to be declared in the exclusion roster.
Refusing to invent a window is right; refusing to say WHY was the defect -- the
reason existed only in a log line and died with the build. An undeclared sourceless
source is now a violation, so "the refusal is reported" is checkable against the
corpus rather than a claim about a variable that no longer exists.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.canonical_dbio import window_notes
from corpus.tools.canonical.certify_types import Violation


def check_partition(conn: sqlite3.Connection) -> tuple[list[Violation], list[str]]:
    found: list[Violation] = []
    reports: list[str] = []
    declared: dict[str, int] = {}
    unassigned_total, sourceless = 0, 0
    for source_id, path in conn.execute(
            "SELECT ID, path FROM tSource ORDER BY ID").fetchall():
        windows = conn.execute(
            "SELECT ID, tick_lo, tick_hi, notes FROM tEncoding WHERE source = ? "
            "ORDER BY tick_lo", (int(source_id),)).fetchall()
        if not windows:
            sourceless += 1
            found += _undeclared(conn, source_id=int(source_id), path=str(path),
                                 declared=declared)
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
    reports.append(f"sources with no encoding: {sourceless}, every one declared as "
                   + (", ".join(f"{kind}={count}"
                                for kind, count in sorted(declared.items()))
                      or "(none)"))
    return found, reports


def _undeclared(conn: sqlite3.Connection, *, source_id: int, path: str,
                declared: dict[str, int]) -> list[Violation]:
    """A sourceless source must say which rule refused it (S10.2)."""
    row = conn.execute(
        "SELECT kind, detail FROM tSegmentReject WHERE source = ?",
        (source_id,)).fetchone()
    if row is None:
        return [Violation(invariant=2, subject=path, message=(
            "was loaded but has no encoding and no tSegmentReject row -- phase 2 "
            "must record WHY it yielded no movement. Leaving the source unsegmented "
            "is legal; leaving the reason in a log line that dies with the build is "
            "not"))]
    declared[str(row[0])] = declared.get(str(row[0]), 0) + 1
    return []


def check_note_marks(conn: sqlite3.Connection) -> list[Violation]:
    """A note is junk XOR release-doubtful, never both (S5/S8.6).

    This was a CHECK while both lived on tNote. Splitting the two sparse relations
    put it out of a single table's reach, so it is gated here -- as every other
    cross-table rule in this corpus already is. A constraint that moves must move to
    somewhere that can fail, or the decomposition silently costs a guarantee.
    """
    return [Violation(invariant=2, subject=f"note {r[0]}", message=(
        f"is marked junk ({r[1]!r}) AND release-doubtful ({r[2]!r}); junk means the "
        f"note should not sound, doubt means a real note was read imperfectly -- "
        f"never both"))
        for r in conn.execute(
            "SELECT j.note, j.reason, d.doubt FROM tNoteJunk j "
            "JOIN tNoteReleaseDoubt d ON d.note = j.note ORDER BY j.note")]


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
