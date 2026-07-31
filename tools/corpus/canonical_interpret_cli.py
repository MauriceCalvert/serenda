"""CLI entry for ``corpus.tools.canonical.canonical_interpret`` (A010: src/ is library code).

The runner edge (A008): the wall clock is read HERE and nowhere below. ``--run-date`` is optional
so ``build_canonical.cmd`` need not invent a date in batch; ``interpret_all`` still requires one as
data, exactly as every other pass does, and a test pins it.
"""

from __future__ import annotations

import argparse
import datetime
import logging
import sqlite3

from corpus.tools.canonical.canonical_interpret import interpret_all


def main() -> None:
    ap = argparse.ArgumentParser(description="Interpret a canonical corpus (Tier 2, phase 9).")
    ap.add_argument("--db", required=True, help="canonical.db to interpret IN PLACE")
    ap.add_argument("--run-date", default=None,
                    help="ISO date stamp for this snapshot (default: today)")
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    run_date = args.run_date or datetime.date.today().isoformat()
    conn = sqlite3.connect(args.db, timeout=60)
    for layer, report in interpret_all(conn, run_date=run_date).items():
        print(f"{layer}: {report}")


if __name__ == "__main__":
    main()
