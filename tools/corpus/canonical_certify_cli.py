"""CLI entry for ``corpus.tools.canonical.canonical_certify`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/canonical/canonical_certify.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""
from __future__ import annotations

import argparse
import logging

from corpus.tools.canonical.canonical_certify import certify
from corpus.tools.canonical.canonical_profile import profile_named
from corpus.tools.canonical.source_roots import checkout_roots

# A CLI owns its logger; borrowing the library's would file this script's output under
# the library's name.
logger: logging.Logger = logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(description="Certify a canonical corpus DB.")
    parser.add_argument("--db", required=True)
    # Which corpus (dcml_programme.md S7); a root the profile has is required, one it lacks refused.
    parser.add_argument("--profile", default="bach", help="bach | scarlatti")
    parser.add_argument("--sources", default="")
    # The committed source root (violin_prelude.md S5.4). Required where the profile has one,
    # for the reason --sources is: invariants 1, 3, 17 and 19 read it, and a gate that could
    # skip a root would pass a corpus that had never loaded it.
    parser.add_argument("--committed", default="")
    # The DCML score root (dcml_programme.md S1): invariants 1, 3 and 17 read it too.
    parser.add_argument("--dcml", required=True)
    parser.add_argument("--exclusions", default="")
    # Invariant 15's fourth check compares a file's marker windows against the movement
    # count the catalogue attests, so the gate reads the same catalogue the loader did.
    # Required rather than defaulted: certifying against a DIFFERENT catalogue than the
    # build used would report a segmentation fault that is really a catalogue mismatch.
    parser.add_argument("--catalogue", required=True)
    args = parser.parse_args()
    profile = profile_named(args.profile)
    for flag, given, has in (("--sources", args.sources, profile.exclusions_path),
                             ("--exclusions", args.exclusions, profile.exclusions_path),
                             ("--committed", args.committed, profile.manifest_path)):
        assert bool(given) == bool(has), (
            f"profile {profile.name!r} {'needs' if has else 'refuses'} {flag}")
    result = certify(db_path=args.db, profile=profile,
                     roots=checkout_roots(sources_dir=args.sources,
                                          committed_dir=args.committed, dcml_dir=args.dcml),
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
