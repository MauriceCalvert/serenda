"""Ensure every corpus DB has the canonical vNote + vPiece views.

vPiece (and its dependency vNote) join the reference tables tScale, tInstrument
and tComposer. build_subset now copies those three whole from the extraction
source, so a fresh extract already has them; this tool's job is the views, which
build_subset does not create -- it DROP+CREATEs vNote and vPiece from the
reference DB (bach.db) so every vPiece is the canonical one that keys off
inferpitch/infermode, never keypitch/keymode. As an idempotent safety net it also
backfills any reference table a legacy extract is still missing (a no-op for
extracts built by the current build_subset).

    PYTHONPATH=. python tools/ensure_vpiece.py [--corpus DIR]
"""
import argparse
import logging
import os
import sqlite3

logger = logging.getLogger("ensure_vpiece")

_REFERENCE = "bach"                        # canonical source DB (basename, no .db)
_DEP_TABLES = ("tScale", "tInstrument", "tComposer")
_DEP_VIEWS = ("vNote", "vPiece")           # dependency order: vPiece reads vNote
_HERE = os.path.dirname(os.path.abspath(__file__))
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "corpus"))


def _object_sql(conn: sqlite3.Connection, name: str) -> str | None:
    """The CREATE sql for a table/view, or None if absent."""
    row = conn.execute("SELECT sql FROM sqlite_master WHERE name = ?", (name,)).fetchone()
    return row[0] if row else None


def _has_table(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (name,)
    ).fetchone() is not None


def ensure_db(target_path: str, ref: sqlite3.Connection) -> int:
    """Copy missing reference tables into target, then (re)create the views.

    Reads from the read-side `ref` connection and writes only the target file, so
    no cross-file lock is taken. Returns the number of reference tables copied.
    """
    tgt = sqlite3.connect(target_path, timeout=30)
    tgt.execute("PRAGMA busy_timeout = 30000")
    copied = 0
    for table in _DEP_TABLES:
        if _has_table(tgt, table):
            continue
        create_sql = _object_sql(ref, table)
        assert create_sql is not None, f"reference DB lacks table {table}"
        tgt.execute(create_sql)
        cur = ref.execute(f"SELECT * FROM {table}")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        placeholders = ", ".join("?" for _ in cols)
        tgt.executemany(
            f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({placeholders})", rows
        )
        copied += 1
    for view in _DEP_VIEWS:
        view_sql = _object_sql(ref, view)
        assert view_sql is not None, f"reference DB lacks view {view}"
        tgt.execute(f"DROP VIEW IF EXISTS {view}")
        tgt.execute(view_sql)
    tgt.commit()
    tgt.close()
    return copied


def ensure_corpus(corpus_dir: str, reference_path: str) -> None:
    """Ensure vPiece on every .db in corpus_dir, sourced from reference_path."""
    assert os.path.exists(reference_path), f"reference DB not found: {reference_path}"
    ref = sqlite3.connect(reference_path, timeout=30)
    ref.execute("PRAGMA busy_timeout = 30000")
    lowered = (_object_sql(ref, "vPiece") or "").lower()
    assert "inferpitch" in lowered and "infermode" in lowered, (
        "reference vPiece must key off inferpitch/infermode -- refusing to "
        "propagate a stale view"
    )
    for name in sorted(f for f in os.listdir(corpus_dir) if f.endswith(".db")):
        target = os.path.join(corpus_dir, name)
        if os.path.abspath(target) == os.path.abspath(reference_path):
            continue
        copied = ensure_db(target, ref)
        logger.info("%s: copied %d reference table(s), recreated vNote+vPiece", name, copied)
    ref.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Ensure vPiece on every corpus DB.")
    parser.add_argument("--corpus", default=_CORPUS, help="corpus dir (default: gestures/corpus)")
    parser.add_argument(
        "--reference", default=os.path.join(_CORPUS, f"{_REFERENCE}.db"),
        help="reference DB to copy views/tables from (default: corpus/bach.db)",
    )
    args = parser.parse_args()
    ensure_corpus(args.corpus, args.reference)
