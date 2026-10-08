"""Phase 1: the identity tables, and work resolution for the merged load pass.

tComposer / tCatalog / tWork / tInstrument are all GIVEN -- from the catalogue and from
the GM map -- so none carries a derivation stamp.

`catalog` determines the composer, which in the old flat tWork was a transitive
dependency on a non-key attribute: every BWV row repeated "Bach". tCatalog removes it,
and it is what makes "JSB only" a query over one small table rather than a scan.

Catalogue-key COLLISION and VERSION handling both left this module on 2026-07-31. The
catalogue is one record per (catalog, number) -- its parser refuses a repeat (E1) and
version rows were collapsed at the source (E12) -- so `populate_works` inserts plainly
and would throw on a duplicate, which is the honest behaviour: a repeat is a defect in
the file, not a state to survive.

`_family_work` went with them. It minted a `variant ''` row for a number whose catalogue
rows were ALL versions (ruling D2), so a filename saying "BWV 997" did not have to pick
between 997.1 and 997.2. There are no version rows left to pick between, and it was the
direct cause of finding 0218: the only key a catalogue movement record could write named
a work holding zero movements.
"""
from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass

from corpus.tools.canonical.catalogue_parse import CatalogueMovement, parse_catalogue
from corpus.tools.canonical.instrument_map import InstrumentMap

logger = logging.getLogger("work_identify")

# Which composer a catalogue is the catalogue OF. Module-private: nothing else needs it,
# and it is the one fact tCatalog exists to hold.
_COMPOSER_OF = {
    "BWV": "J. S. Bach",
    "BWV Anh": "attributed to J. S. Bach",
    "F": "W. F. Bach",
    "Wq": "C. P. E. Bach",
    "H": "C. P. E. Bach",
    # Kirkpatrick: Domenico Scarlatti's sonatas, built into scarlatti.db from the DCML scores
    # (dcml_programme.md S7). Reached only through a DCML source's name.
    "K": "Domenico Scarlatti",
}


@dataclass(frozen=True)
class WorkRef:
    work_id: int | None
    kind: str          # 'exact' | 'letter_fold' | 'foreign' | 'none'
    note: str          # human-readable, for the ambiguity report ('' when clean)
    # The catalogue's key for the work, carried so the load pass can hand it to
    # `plan_key` without a second query (#0241). None where the catalogue states none.
    work_key: str | None = None
    # The catalogue's genre for the work, carried the same way and for the same reason
    # (#0252): a work that the catalogue divides into no movements, encoded as a file that
    # yields one unattested window, IS its movement -- so the work's genre is that
    # movement's genre, and `plan_file` cannot know it without being handed it. None where
    # the catalogue states none, and always None for a foreign work, which has no record.
    work_genre: str | None = None


def _composer(conn: sqlite3.Connection, name: str) -> int:
    conn.execute("INSERT OR IGNORE INTO tComposer (name) VALUES (?)", (name,))
    return int(conn.execute(
        "SELECT ID FROM tComposer WHERE name = ?", (name,)).fetchone()[0])


def ensure_catalog(conn: sqlite3.Connection, catalog: str) -> None:
    """Create the catalogue and its composer if absent. Foreign catalogues are minted
    from filenames (ruling D1), so they arrive during the load rather than from the
    catalogue file, and both routes land here."""
    assert catalog in _COMPOSER_OF, (
        f"catalogue {catalog!r} has no composer. tCatalog exists to remove the "
        f"transitive dependency catalog -> composer, so a new catalogue is a decision "
        f"about whose music it is -- add it to _COMPOSER_OF.")
    conn.execute("INSERT OR IGNORE INTO tCatalog (catalog, composer) VALUES (?, ?)",
                 (catalog, _composer(conn, _COMPOSER_OF[catalog])))


def populate_works(conn: sqlite3.Connection, *, catalogue_path: str) -> int:
    """Insert one tWork per catalogue record; returns the row count."""
    existing = conn.execute("SELECT COUNT(*) FROM tWork").fetchone()[0]
    assert existing == 0, (
        f"tWork already holds {existing} rows -- phase 1 populates a fresh build "
        f"exactly once; re-running it is a fresh-DB operation.")
    for work in parse_catalogue(catalogue_path).works:
        ensure_catalog(conn, work.catalog)
        conn.execute(
            "INSERT INTO tWork (catalog, catalog_number, title, section, genre, "
            "work_key, scoring, composed) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (work.catalog, work.catalog_number, work.title, work.section, work.genre,
             work.work_key, work.scoring, work.composed))
    inserted = int(conn.execute("SELECT COUNT(*) FROM tWork").fetchone()[0])
    logger.info("tWork: %d rows over %d catalogues", inserted, int(conn.execute(
        "SELECT COUNT(*) FROM tCatalog").fetchone()[0]))
    return inserted


def populate_instruments(conn: sqlite3.Connection, *,
                         instruments: InstrumentMap) -> dict[str, int]:
    """Every instrument the map CAN assert, so the roster is the map's, not the corpus's.

    Writing only the ones this corpus happens to use would make tInstrument a summary of
    the data rather than the vocabulary it is read against, and a later build with one
    more recorder would silently widen it.
    """
    for name in instruments.names:
        conn.execute("INSERT OR IGNORE INTO tInstrument (name) VALUES (?)", (name,))
    return {str(n): int(i) for i, n in conn.execute("SELECT ID, name FROM tInstrument")}


def catalogue_movements(catalogue_path: str) -> dict[tuple[str, str],
                                                     dict[int, CatalogueMovement]]:
    """(catalog, number) -> ordinal -> record. The titling and metre evidence E15/E13
    rank first, read once at build time (E11) and never joined to again."""
    return {(w.catalog, w.catalog_number): {m.ordinal: m for m in w.movements}
            for w in parse_catalogue(catalogue_path).works if w.movements}


def resolve_work(conn: sqlite3.Connection, *, catalog: str, number: str,
                 letter: str) -> WorkRef:
    """Match a filename-derived key to a tWork row.

    One row per key, so the match is a lookup. A letter key with no catalogue work
    (`957v`, `1074i`) folds to its integer row and is reported: the letter is the
    filename's, not the catalogue's, and refusing the file over it would lose music the
    catalogue does name.
    """
    key = number + letter
    row = conn.execute(
        "SELECT ID, work_key, genre FROM tWork WHERE catalog = ? AND catalog_number = ?",
        (catalog, key)).fetchone()
    if row is not None:
        return WorkRef(work_id=int(row[0]), kind="exact", note="",
                       work_key=None if row[1] is None else str(row[1]),
                       work_genre=None if row[2] is None else str(row[2]))
    if letter:
        folded = resolve_work(conn, catalog=catalog, number=number, letter="")
        if folded.work_id is not None:
            return WorkRef(work_id=folded.work_id, kind="letter_fold", work_key=folded.work_key,
                           work_genre=folded.work_genre, note=(
                f"{catalog} {key}: no such catalogue work; folded to {catalog} {number}"))
    return WorkRef(work_id=None, kind="none", note=f"{catalog} {key}: no catalogue work")


def resolve_foreign(conn: sqlite3.Connection, *, catalog: str, number: str,
                    title: str) -> WorkRef:
    """Mint (or find) the work of a catalogue the file names but bach_catalogue.yaml
    does not carry -- Wq / H / F (ruling D1).

    Identifying them keeps "JSB only" a query over tCatalog rather than a deletion. They
    have no catalogue record, so the filename is their whole provenance and the title
    comes from it; `BWV Anh` is NOT here, because the catalogue does carry its 215 works
    and the corpus's filename-derived numbers join them exactly.
    """
    ensure_catalog(conn, catalog)
    conn.execute(
        "INSERT OR IGNORE INTO tWork (catalog, catalog_number, title, section) "
        "VALUES (?, ?, ?, 'filename')", (catalog, number, title))
    found = conn.execute("SELECT ID FROM tWork WHERE catalog = ? AND catalog_number = ?",
                         (catalog, number)).fetchone()
    return WorkRef(work_id=int(found[0]), kind="foreign",
                   note=f"{catalog} {number}: identified from the filename")
