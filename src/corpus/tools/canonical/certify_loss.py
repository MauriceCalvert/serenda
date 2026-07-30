"""Invariant 1 -- no silent loss (spec S10.1), the strongest gate in the spec.

Every message of every source file is accounted for: notes as tNote rows, matched
note-offs as release_tick, end_of_track as the chunk bound, and EVERYTHING else as
exactly one row in tTempo / tTimeSignature / tKeySignature / tEvent, counted per
message type so no class -- lyrics, cues, control changes, sysex -- can vanish
quietly. The counts come from certify_recount, which re-reads the file independently
of the loader.

Also gates the exclusion roster (population design S7): a file loaded despite being
excluded, or present on disk but neither loaded nor excluded, is a violation.
"""
from __future__ import annotations

import os
import sqlite3

from corpus.tools.canonical.certify_recount import recount
from corpus.tools.canonical.certify_types import Violation

_SIMPLE = (("tTempo", "tempos"), ("tTimeSignature", "time_sigs"),
           ("tKeySignature", "key_sigs"))
_DOUBT = (("overlap_truncated", "truncated"), ("hanging", "hanging"))
_JUNK = ("zero_duration", "percussion", "out_of_range")


def check_source(conn: sqlite3.Connection, *, source_id: int,
                 path: str) -> list[Violation]:
    """Recount one file and compare every number against the DB."""
    counted = recount(path=path)
    found: list[Violation] = []
    _compare(found=found, path=path, what="chunks", expected=counted.chunks,
             stored=_scalar(conn, "SELECT COUNT(*) FROM tTrack WHERE source = ?",
                            source_id))
    _compare(found=found, path=path, what="notes", expected=counted.notes,
             stored=_scalar(
                 conn, "SELECT COUNT(*) FROM tNote n JOIN tTrack t "
                 "ON n.track = t.ID WHERE t.source = ?", source_id))
    for table, attribute in _SIMPLE:
        _compare(found=found, path=path, what=table,
                 expected=getattr(counted, attribute), stored=_scalar(
                     conn, f"SELECT COUNT(*) FROM {table} x JOIN tTrack t "
                     f"ON x.track = t.ID WHERE t.source = ?", source_id))
    _compare_kinds(found=found, conn=conn, source_id=source_id, path=path,
                   counted=counted)
    for stored, attribute in _DOUBT:
        _compare(found=found, path=path, what=f"release_doubt={stored}",
                 expected=getattr(counted, attribute), stored=_scalar(
                     conn, "SELECT COUNT(*) FROM tNoteReleaseDoubt x "
                     "JOIN tNote n ON x.note = n.ID JOIN tTrack t "
                     "ON n.track = t.ID WHERE t.source = ? AND x.doubt = ?",
                     source_id, stored))
    for reason in _JUNK:
        _compare(found=found, path=path, what=f"junk_reason={reason}",
                 expected=getattr(counted, reason), stored=_scalar(
                     conn, "SELECT COUNT(*) FROM tNoteJunk x "
                     "JOIN tNote n ON x.note = n.ID JOIN tTrack t "
                     "ON n.track = t.ID WHERE t.source = ? AND x.reason = ?",
                     source_id, reason))
    return found


def _compare_kinds(*, found: list[Violation], conn: sqlite3.Connection,
                   source_id: int, path: str, counted) -> None:
    stored = {str(k): int(n) for k, n in conn.execute(
        "SELECT e.kind, COUNT(*) FROM tEvent e JOIN tTrack t ON e.track = t.ID "
        "WHERE t.source = ? GROUP BY e.kind", (source_id,))}
    for kind in sorted(set(stored) | set(counted.events)):
        _compare(found=found, path=path, what=f"tEvent[{kind}]",
                 expected=counted.events.get(kind, 0),
                 stored=stored.get(kind, 0))


def check_roster(conn: sqlite3.Connection, *, sources_dir: str,
                 excluded: frozenset[str]) -> list[Violation]:
    """Disk roster versus tSource plus the declared exclusions."""
    on_disk = {n for n in os.listdir(sources_dir) if n.lower().endswith(".mid")}
    loaded = {os.path.basename(str(r[0])) for r in
              conn.execute("SELECT path FROM tSource")}
    found = [Violation(invariant=1, subject=name, message=(
        "is declared excluded but was loaded anyway -- the roster and the corpus "
        "disagree about what the build contains"))
        for name in sorted(loaded & excluded)]
    found += [Violation(invariant=1, subject=name, message=(
        "is on disk but neither loaded nor declared in source_exclusions.yaml -- a "
        "source may not go missing silently (spec S8.9)"))
        for name in sorted(on_disk - loaded - excluded)]
    return found


def _scalar(conn: sqlite3.Connection, sql: str, *params) -> int:
    return int(conn.execute(sql, params).fetchone()[0])


def _compare(*, found: list[Violation], path: str, what: str, expected: int,
             stored: int) -> None:
    if expected == stored:
        return
    found.append(Violation(invariant=1, subject=path, message=(
        f"{what}: the file holds {expected}, the DB holds {stored} -- data was "
        f"lost or invented at load")))
