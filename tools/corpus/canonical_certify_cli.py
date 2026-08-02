"""CLI entry for ``corpus.tools.canonical.canonical_certify`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/canonical/canonical_certify.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""
from __future__ import annotations

import argparse
import logging

from corpus.tools.canonical.canonical_certify import certify

# A CLI owns its logger; borrowing the library's would file this script's output under
# the library's name.
logger: logging.Logger = logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(description="Certify a canonical corpus DB.")
    parser.add_argument("--db", required=True)
    parser.add_argument("--sources", required=True)
    parser.add_argument("--exclusions", required=True)
    # Invariant 15's fourth check compares a file's marker windows against the movement
    # count the catalogue attests, so the gate reads the same catalogue the loader did.
    # Required rather than defaulted: certifying against a DIFFERENT catalogue than the
    # build used would report a segmentation fault that is really a catalogue mismatch.
    parser.add_argument("--catalogue", required=True)
    args = parser.parse_args()
    result = certify(db_path=args.db, sources_dir=args.sources,
                     exclusions_path=args.exclusions, catalogue_path=args.catalogue)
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
