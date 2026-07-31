"""CLI entry for ``corpus.tools.canonical.canonical_decorate`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/canonical/canonical_decorate.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import datetime
import logging
import sqlite3
import sys

from corpus.tools.canonical.canonical_decorate import decorate_all


def main() -> None:
    ap = argparse.ArgumentParser(description="Decorate a canonical corpus (Tier 1).")
    ap.add_argument("--db", required=True, help="canonical.db to decorate IN PLACE")
    ap.add_argument("--ran-at", default=None,
                    help="ISO timestamp for the derivation stamp (default: now)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    # The runner edge reads the wall clock (A008), so build_canonical.cmd need not invent a
    # timestamp in batch; decorate_all still takes one as data and a test pins it.
    args.ran_at = args.ran_at or datetime.datetime.now().isoformat(timespec="seconds")
    conn = sqlite3.connect(args.db, timeout=60)
    derivation = decorate_all(conn, ran_at=args.ran_at)
    print(f"decorated {args.db} (derivation {derivation})")


if __name__ == "__main__":
    main()
