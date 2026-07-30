"""CLI entry for ``analysis.interpret.piececlass_build`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/interpret/piececlass_build.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import sys
from analysis.interpret import piececlass, piececlass_schema

from analysis.interpret.piececlass_build import build_piececlass


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 piece classification for bach_clean.db")
    ap.add_argument("--db", default="corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"piececlass: {build_piececlass(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
