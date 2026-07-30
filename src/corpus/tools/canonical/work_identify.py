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
    kind: str          # 'exact' | 'variant_family' | 'letter_fold' | 'foreign' | 'none'
    note: str          # human-readable, for the ambiguity report ('' when clean)


def resolve_work(conn: sqlite3.Connection, *, number: str, letter: str) -> WorkMatch:
    """Match a filename-derived (number, letter) key to a tWork row (design S1b)."""
    key = number + letter
    rows = conn.execute(
        "SELECT ID, variant, title FROM tWork WHERE catalog = 'BWV' AND "
        "catalog_number = ? ORDER BY (variant != ''), catalog_row", (key,)).fetchall()
    if rows:
        work_id, variant, title = rows[0]
        if variant == "":
            return WorkMatch(work_id=int(work_id), kind="exact", note="")
        return _family_work(conn, key=key, rows=rows, title=str(title))
    if letter:
        folded = resolve_work(conn, number=number, letter="")
        if folded.work_id is not None:
            return WorkMatch(work_id=folded.work_id, kind="letter_fold", note=(
                f"BWV {key}: no such catalogue work; folded to BWV {number}"))
    return WorkMatch(work_id=None, kind="none", note=f"BWV {key}: no catalogue work")


def _family_work(conn: sqlite3.Connection, *, key: str, rows: list,
                 title: str) -> WorkMatch:
    """A key whose catalogue rows are ALL versions gets a family row (ruling D2).

    Picking one version would be defaulting -- the filename says BWV4, not BWV4.1 --
    so the work is represented at the level the source actually identifies: variant
    '', `catalog_row` NULL (no single row is its provenance), and the version rows
    stay beside it for whoever wants them. Only the title is carried over, because the
    versions share the work's name; key, scoring and date differ between versions and
    are left NULL rather than borrowed from an arbitrary one.
    """
    conn.execute(
        "INSERT OR IGNORE INTO tWork (catalog, catalog_number, variant, title) "
        "VALUES ('BWV', ?, '', ?)", (key, title))
    found = conn.execute(
        "SELECT ID FROM tWork WHERE catalog = 'BWV' AND catalog_number = ? "
        "AND variant = ''", (key,)).fetchone()
    return WorkMatch(work_id=int(found[0]), kind="variant_family", note=(
        f"BWV {key}: {len(rows)} catalogue rows, all versions; represented by a "
        f"family work (variant '')"))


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
