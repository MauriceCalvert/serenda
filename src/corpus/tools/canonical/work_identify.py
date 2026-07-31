"""Phase 1: tWork from the catalogue, and work resolution for phase 2.

tWork carries no derivation stamp: it is given-from-catalogue.

Catalogue-key COLLISION and VERSION handling both left this module on 2026-07-31. The
catalogue is now one record per (catalog, number) -- its parser refuses a repeat rather
than reporting a surplus (E1), and version rows were collapsed at the source under E12.
So `populate_works` inserts plainly and would throw on a duplicate, which is the honest
behaviour: a repeat is a defect in the file, not a state to survive.

`_family_work` went with them. It minted a `variant ''` row for a number whose catalogue
rows were ALL versions (ruling D2), so that a filename saying "BWV 997" did not have to
pick between 997.1 and 997.2. There are no version rows left to pick between, so the
family work has nothing to represent -- and it was the direct cause of finding 0218,
where the only key the catalogue could write reached a work with zero movements.
"""
from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.catalogue_parse import parse_catalogue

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
    for work in parse.works:
        conn.execute(
            "INSERT INTO tWork (catalog, catalog_number, variant, title, "
            "work_key, scoring, composed, catalog_row) VALUES (?, ?, '', ?, ?, ?, ?, NULL)",
            (work.catalog, work.catalog_number, work.title, work.work_key,
             work.scoring, work.composed))
    inserted = conn.execute("SELECT COUNT(*) FROM tWork").fetchone()[0]
    logger.info("tWork: %d rows", inserted)
    return int(inserted)


@dataclass(frozen=True)
class WorkMatch:
    work_id: int | None
    kind: str          # 'exact' | 'letter_fold' | 'foreign' | 'none'
    note: str          # human-readable, for the ambiguity report ('' when clean)


def resolve_work(conn: sqlite3.Connection, *, number: str, letter: str) -> WorkMatch:
    """Match a filename-derived (number, letter) key to a tWork row (design S1b).

    One row per key, so the match is a lookup. A letter key with no catalogue work
    (`957v`, `1074i`) folds to its integer row and is reported: the letter is the
    filename's, not the catalogue's, and refusing the file over it would lose music the
    catalogue does name.
    """
    key = number + letter
    row = conn.execute(
        "SELECT ID FROM tWork WHERE catalog = 'BWV' AND catalog_number = ?",
        (key,)).fetchone()
    if row is not None:
        return WorkMatch(work_id=int(row[0]), kind="exact", note="")
    if letter:
        folded = resolve_work(conn, number=number, letter="")
        if folded.work_id is not None:
            return WorkMatch(work_id=folded.work_id, kind="letter_fold", note=(
                f"BWV {key}: no such catalogue work; folded to BWV {number}"))
    return WorkMatch(work_id=None, kind="none", note=f"BWV {key}: no catalogue work")


def resolve_foreign(conn: sqlite3.Connection, *, catalog: str, number: str,
                    title: str) -> WorkMatch:
    """Mint (or find) the work of a non-BWV catalogue -- Wq / H / F / BWV Anh (D1).

    `bach_catalogue.yaml` holds BWV only, so these works have no catalogue row and
    `catalog_row` stays NULL: the filename is their whole provenance, and saying so is
    honest where inventing a row would not be. Identifying them keeps "JSB only" a
    query over `catalog` rather than a deletion -- the S4 lesson that cost 223 pieces.
    """
    conn.execute(
        "INSERT OR IGNORE INTO tWork (catalog, catalog_number, variant, title) "
        "VALUES (?, ?, '', ?)", (catalog, number, title))
    found = conn.execute(
        "SELECT ID FROM tWork WHERE catalog = ? AND catalog_number = ? "
        "AND variant = ''", (catalog, number)).fetchone()
    return WorkMatch(work_id=int(found[0]), kind="foreign",
                     note=f"{catalog} {number}: identified from the filename")
