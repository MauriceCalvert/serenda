"""Phase 7 (spec S10): the MANDATORY certify gate. Never omit it.

Usage (from src/corpus/, PYTHONPATH=.):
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

from corpus.tools.canonical import (certify_agreement, certify_counts, certify_decoration,
                             certify_determinism, certify_fields, certify_interpret,
                             certify_junk, certify_loss, certify_selection,
                             certify_structure)
from corpus.tools.canonical.canonical_constants import DURATION_DOUBT_MAX
from corpus.tools.canonical.canonical_dbio import connect_ro
from corpus.tools.canonical.certify_types import CertifyResult, Violation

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
    violations += certify_structure.check_note_marks(conn)
    violations += certify_selection.check_selection(conn)
    violations += certify_selection.check_ordinals(conn)
    violations += certify_agreement.check_agreement(conn)
    violations += certify_agreement.check_window_provenance(conn)
    violations += certify_junk.check_junk(conn)
    field_violations, field_reports = certify_fields.check_fields(conn)
    count_violations, count_reports = certify_counts.check_counts(conn)
    deco_violations, deco_reports = certify_decoration.check_decoration(conn)
    t2_violations, t2_reports = certify_interpret.check_interpretation(conn)
    violations += field_violations + count_violations + deco_violations + t2_violations
    reports = ([f"excluded sources: {len(excluded)}"] + reports
               + _counts(conn) + _duration_budget(conn) + derivation_reports
               + determinism_reports + field_reports + count_reports + deco_reports
               + t2_reports)
    conn.close()
    return CertifyResult(violations=tuple(violations), reports=tuple(reports))


def _excluded(path: str) -> frozenset[str]:
    assert os.path.isfile(path), f"exclusions roster not found: {path!r}"
    with open(path, encoding="utf-8") as handle:
        raw = yaml.safe_load(handle)
    assert isinstance(raw, dict) and isinstance(raw.get("exclusions"), list), (
        f"{path}: expected a mapping with an 'exclusions' list")
    return frozenset(str(entry["file"]) for entry in raw["exclusions"])


def _duration_budget(conn: sqlite3.Connection) -> list[str]:
    """Name the encodings whose doubtful share exceeds the duration budget (D10).

    The operator ruled that this corpus KEEPS its IOI durations and flags them rather
    than withholding them above the budget -- so the flag has to be impossible to miss.
    An over-budget encoding is a legal state, never a violation; what would be
    indefensible is shipping one silently. `vMovementStrict` and `vNoteStrict` serve
    the withholding semantics to anyone who wants them (canonical_views).
    """
    over, total = conn.execute(
        "SELECT COUNT(*) FILTER (WHERE duration_doubt * 1.0 / notes > ?), COUNT(*) "
        "FROM tEncoding WHERE duration_doubt IS NOT NULL AND notes > 0",
        (DURATION_DOUBT_MAX,)).fetchone()
    worst = conn.execute(
        "SELECT e.ID, s.path, e.duration_doubt * 1.0 / e.notes FROM tEncoding e "
        "JOIN tSource s ON e.source = s.ID WHERE e.duration_doubt IS NOT NULL "
        "AND e.notes > 0 ORDER BY 3 DESC, e.ID LIMIT ?", (_WORST_SHOWN,)).fetchall()
    lines = [f"encodings over the {DURATION_DOUBT_MAX:.0%} duration-doubt budget: "
             f"{int(over)} of {int(total)} (durations KEPT and flagged -- operator "
             f"ruling D10; vNoteStrict withholds them)"]
    return lines + [f"  worst: encoding {r[0]} {float(r[2]):.1%} {os.path.basename(r[1])}"
                    for r in worst]


# Enough to see the shape of the tail without turning the report into a data dump.
_WORST_SHOWN = 5


def _counts(conn: sqlite3.Connection) -> list[str]:
    tables = ("tSource", "tTrack", "tNote", "tWork", "tMovement", "tEncoding",
              "tEvent")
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
