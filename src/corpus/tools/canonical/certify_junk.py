"""Invariant 9 -- junk agrees with its measurement (spec S10.9).

`junk_notes` counts junk_reason marks ONLY. A note carrying release_doubt is a real
note read imperfectly (S5) and must never push a movement over JUNK_MAX -- counting
one as junk is the reject this gate exists to catch.
"""
from __future__ import annotations

import sqlite3

from corpus.tools.canonical.canonical_constants import JUNK_MAX
from corpus.tools.canonical.canonical_dbio import window_notes
from corpus.tools.canonical.certify_types import Violation


def check_junk(conn: sqlite3.Connection) -> list[Violation]:
    found: list[Violation] = []
    for enc_id, source_id, lo, hi, stored, is_junk, notes in conn.execute(
            "SELECT ID, source, tick_lo, tick_hi, junk_notes, is_junk, notes "
            "FROM tEncoding ORDER BY ID").fetchall():
        if stored is None:
            continue
        window = window_notes(conn, source_id=int(source_id), tick_lo=int(lo),
                              tick_hi=int(hi))
        actual = sum(1 for n in window if n["junk_reason"] is not None)
        subject = f"encoding {enc_id}"
        if actual != int(stored):
            found.append(Violation(invariant=9, subject=subject, message=(
                f"stores junk_notes = {stored} but its window holds {actual} "
                f"junk_reason marks (release_doubt notes are NOT junk -- S5)")))
        expected = int(actual / max(int(notes), 1) > JUNK_MAX)
        if expected != int(is_junk):
            found.append(Violation(invariant=9, subject=subject, message=(
                f"is_junk = {is_junk} but {actual}/{notes} "
                f"{'exceeds' if expected else 'does not exceed'} JUNK_MAX "
                f"({JUNK_MAX})")))
    return found
