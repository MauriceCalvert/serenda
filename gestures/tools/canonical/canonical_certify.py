"""Phase 7 (spec S10): the MANDATORY certify gate. Never omit it.

Usage (from gestures/, PYTHONPATH=.):
    python -m tools.canonical.canonical_certify --db corpus/canonical.db
        --sources E:/Music/midi/Bach --exclusions tools/canonical/source_exclusions.yaml

Runs every S10 invariant, prints the legal-state report ALWAYS, and exits 1 on any
violation. Opens the DB strictly read-only: a gate that could write is not a gate.
"""
from __future__ import annotations

import argparse
import logging
import os
import sqlite3

import yaml

from tools.canonical import (certify_agreement, certify_determinism, certify_junk,
                             certify_loss, certify_selection, certify_structure)
from tools.canonical.canonical_dbio import connect_ro
from tools.canonical.certify_types import CertifyResult, Violation

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("canonical_certify")


def certify(*, db_path: str, sources_dir: str,
            exclusions_path: str) -> CertifyResult:
    conn = connect_ro(db_path)
    excluded = _excluded(exclusions_path)
    violations: list[Violation] = list(
        certify_loss.check_roster(conn, sources_dir=sources_dir, excluded=excluded))
    for source_id, path in conn.execute(
            "SELECT ID, path FROM tSource ORDER BY ID").fetchall():
        violations += certify_loss.check_source(conn, source_id=int(source_id),
                                                path=str(path))
    partition, reports = certify_structure.check_partition(conn)
    stale_violations, derivation_reports = certify_agreement.check_derivation(conn)
    determinism, determinism_reports = certify_determinism.check_determinism(conn)
    violations += partition + stale_violations + determinism
    violations += certify_structure.check_windows(conn)
    violations += certify_structure.check_voice_locality(conn)
    violations += certify_selection.check_selection(conn)
    violations += certify_selection.check_ordinals(conn)
    violations += certify_agreement.check_agreement(conn)
    violations += certify_junk.check_junk(conn)
    reports = ([f"excluded sources: {len(excluded)}"] + reports
               + _counts(conn) + derivation_reports + determinism_reports)
    conn.close()
    return CertifyResult(violations=tuple(violations), reports=tuple(reports))


def _excluded(path: str) -> frozenset[str]:
    assert os.path.isfile(path), f"exclusions roster not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("exclusions"), list), (
        f"{path}: expected a mapping with an 'exclusions' list")
    return frozenset(str(entry["file"]) for entry in raw["exclusions"])


def _counts(conn: sqlite3.Connection) -> list[str]:
    tables = ("tSource", "tTrack", "tNote", "tWork", "tMovement", "tEncoding",
              "tVoice", "tEvent")
    counts = ", ".join(
        f"{t}={conn.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]}"
        for t in tables)
    canonical = conn.execute(
        "SELECT COUNT(*) FROM tEncoding WHERE is_canonical = 1").fetchone()[0]
    return [f"rows: {counts}", f"canonical encodings: {canonical}"]


def main() -> int:
    parser = argparse.ArgumentParser(description="Certify a canonical corpus DB.")
    parser.add_argument("--db", required=True)
    parser.add_argument("--sources", required=True)
    parser.add_argument("--exclusions", required=True)
    args = parser.parse_args()
    result = certify(db_path=args.db, sources_dir=args.sources,
                     exclusions_path=args.exclusions)
    for line in result.reports:
        logger.info("report: %s", line)
    for violation in result.violations:
        logger.error("INVARIANT %d %s: %s", violation.invariant, violation.subject,
                     violation.message)
    logger.info("certify: %s (%d violations)",
                "GREEN" if result.green else "FAILED", len(result.violations))
    return 0 if result.green else 1


if __name__ == "__main__":
    raise SystemExit(main())
