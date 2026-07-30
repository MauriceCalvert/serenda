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
_CORPUS = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "corpus"))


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
    assert os.path.basename(target_path).lower() != "bach.db", (
        "bach.db is retired read-only for provenance (canonical_corpus_spec.md section 12): "
        "ensure_db DROP+CREATEs views in its target, which is a forbidden write on the "
        "retired corpus. It may serve as the read-only REFERENCE, never the target."
    )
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


def _is_legacy_schema(path: str) -> bool:
    """True iff the DB carries the legacy tPiece schema this tool exists to serve.

    canonical.db (canonical_corpus_spec.md section 12) lives in the same corpus dir but has a
    different schema; sweeping bach.db's views into it would inject a foreign vPiece into
    a from-scratch corpus, so the sweep writes ONLY legacy-schema DBs.
    """
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=30)
    con.execute("PRAGMA busy_timeout = 30000")
    legacy = _has_table(con, "tPiece")
    con.close()
    return legacy


def ensure_corpus(corpus_dir: str, reference_path: str) -> None:
    """Ensure vPiece on every LEGACY-schema .db in corpus_dir, from reference_path.

    The reference is opened read-only: it is a source of view SQL, never a write target
    (bach.db is retired read-only, canonical_corpus_spec.md section 12).
    """
    assert os.path.exists(reference_path), f"reference DB not found: {reference_path}"
    ref = sqlite3.connect(f"file:{reference_path}?mode=ro", uri=True)
    lowered = (_object_sql(ref, "vPiece") or "").lower()
    assert "inferpitch" in lowered and "infermode" in lowered, (
        "reference vPiece must key off inferpitch/infermode -- refusing to "
        "propagate a stale view"
    )
    for name in sorted(f for f in os.listdir(corpus_dir) if f.lower().endswith(".db")):
        target = os.path.join(corpus_dir, name)
        if os.path.normcase(os.path.abspath(target)) == os.path.normcase(os.path.abspath(reference_path)):
            continue
        if name.lower() == "bach.db":
            logger.info("%s: skipped -- retired read-only provenance, never a write "
                        "target (canonical_corpus_spec.md section 12)", name)
            continue
        if not _is_legacy_schema(target):
            logger.info("%s: skipped -- no tPiece, not a legacy-schema DB "
                        "(canonical_corpus_spec.md section 12)", name)
            continue
        copied = ensure_db(target, ref)
        logger.info("%s: copied %d reference table(s), recreated vNote+vPiece", name, copied)
    ref.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Ensure vPiece on every corpus DB.")
    parser.add_argument("--corpus", default=_CORPUS, help="corpus dir (default: <repo>/corpus)")
    parser.add_argument(
        "--reference", default=os.path.join(_CORPUS, f"{_REFERENCE}.db"),
        help="reference DB to copy views/tables from (default: corpus/bach.db)",
    )
    args = parser.parse_args()
    ensure_corpus(args.corpus, args.reference)
