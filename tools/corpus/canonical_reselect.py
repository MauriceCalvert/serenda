"""Re-run quality + selection over an EXISTING corpus (spec S6's staleness report).

Usage (from src/corpus/, python tools/corpus/canonical_reselect.py --db corpus/canonical.db [--adopt]

Why this exists as its own entry point: `canonical_build` creates the DB from scratch
and refuses an existing target, so inside a build there is never a previous winner to
differ from -- `would_change` could never fire there, and the spec's promise that "a
rebuild REPORTS every movement whose winner would now differ instead of swapping it"
would be a claim about unreachable code. Improving the quantise or quality passes is
exactly when that promise matters, and this is where it is kept: re-measure, re-select,
and print what WOULD move. Nothing moves until `--adopt` says so; operator pins are
never touched either way (S10.5).
"""
from __future__ import annotations

import argparse
import datetime
import logging
import os

from corpus.tools import canonical as _canonical_pkg
from corpus.tools.canonical import canonical_dbio
from corpus.tools.canonical.canonical_select import select_canonical
from corpus.tools.canonical.encoding_quality import measure_quality

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("canonical_reselect")

_PKG = os.path.dirname(os.path.abspath(_canonical_pkg.__file__))


def reselect(*, db_path: str, adopt: bool) -> int:
    """Re-measure quality and re-select; returns the count that would change."""
    assert os.path.isfile(db_path), f"corpus not found: {db_path!r}"
    ran_at = datetime.datetime.now().isoformat(timespec="seconds")
    conn = canonical_dbio.connect(db_path=db_path)
    measure_quality(conn, ran_at=ran_at)
    report = select_canonical(conn, rules_path=os.path.join(_PKG,
                                                            "selection_rules.yaml"),
                              pins_path=os.path.join(_PKG, "operator_pins.yaml"),
                              ran_at=ran_at, adopt=adopt)
    for line in report.would_change:
        logger.info("would change: %s", line)
    logger.info("reselect: %d canonical (%d pinned); %d would change%s",
                report.selected, report.pinned, len(report.would_change),
                " -- ADOPTED" if adopt else " -- kept, re-run with --adopt to accept")
    conn.commit()
    conn.close()
    return len(report.would_change)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Re-measure quality and re-select canonical encodings.")
    parser.add_argument("--db", required=True)
    parser.add_argument("--adopt", action="store_true",
                        help="accept the new winners instead of only reporting them")
    args = parser.parse_args()
    reselect(db_path=args.db, adopt=args.adopt)
