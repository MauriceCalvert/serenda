"""Phase 1 (spec S8): tWork from the catalogue, and work resolution for phase 2.

tWork carries no derivation stamp: it is given-from-catalogue, and catalog_row is its
provenance (population design S1a). 26 catalogue keys collide (measured); the FIRST
row in catalogue order wins -- nothing in the data can arbitrate (all colliding
groups carry identical DB-id lists), so first-in-order is the one deterministic,
auditable choice. Surplus rows are counted and reported by the caller.
"""
from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass

from tools.canonical.catalogue_parse import parse_catalogue

logger = logging.getLogger("work_identify")

WORK_PASS = "work_identify"
WORK_VERSION = "1.0.0"


def populate_works(conn: sqlite3.Connection, *, catalogue_path: str) -> int:
    """Insert one tWork per normalised work-row key; returns the row count."""
    existing = conn.execute("SELECT COUNT(*) FROM tWork").fetchone()[0]
    assert existing == 0, (
        f"tWork already holds {existing} rows -- phase 1 populates a fresh build "
        f"exactly once; re-running it is a fresh-DB operation."
    )
    parse = parse_catalogue(catalogue_path)
    surplus = 0
    for work in parse.works:
        cur = conn.execute(
            "INSERT OR IGNORE INTO tWork (catalog, catalog_number, variant, title, "
            "work_key, scoring, composed, catalog_row) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            ("BWV", work.catalog_number, work.variant, work.title, work.work_key,
             work.scoring, work.composed, work.catalog_row))
        surplus += int(cur.rowcount == 0)
    inserted = conn.execute("SELECT COUNT(*) FROM tWork").fetchone()[0]
    logger.info("tWork: %d rows (%d colliding surplus skipped, %d unparseable work "
                "rows at lines %s)", inserted, surplus,
                len(parse.unparseable_rows), list(parse.unparseable_rows))
    return int(inserted)


@dataclass(frozen=True)
class WorkMatch:
    work_id: int | None
    kind: str          # 'exact' | 'versioned_first' | 'letter_fold' | 'none'
    note: str          # human-readable, for the ambiguity report ('' when clean)


def resolve_work(conn: sqlite3.Connection, *, number: str, letter: str) -> WorkMatch:
    """Match a filename-derived (number, letter) key to a tWork row (design S1b)."""
    key = number + letter
    rows = conn.execute(
        "SELECT ID, variant, catalog_row FROM tWork WHERE catalog = 'BWV' AND "
        "catalog_number = ? ORDER BY (variant != ''), catalog_row", (key,)).fetchall()
    if rows:
        work_id, variant, _ = rows[0]
        if len(rows) == 1 and variant == "":
            return WorkMatch(work_id=int(work_id), kind="exact", note="")
        return WorkMatch(work_id=int(work_id), kind="versioned_first", note=(
            f"BWV {key}: {len(rows)} catalogue rows; attached to the first in "
            f"catalogue order (variant {variant!r})"))
    if letter:
        folded = resolve_work(conn, number=number, letter="")
        if folded.work_id is not None:
            return WorkMatch(work_id=folded.work_id, kind="letter_fold", note=(
                f"BWV {key}: no such catalogue work; folded to BWV {number}"))
    return WorkMatch(work_id=None, kind="none", note=f"BWV {key}: no catalogue work")
