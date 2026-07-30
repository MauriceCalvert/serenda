"""CLI entry for ``analysis.interpret.cadence_build`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/interpret/cadence_build.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import sys

from analysis.interpret.cadence_build import build_cadences


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 cadences + sections for bach_clean.db")
    ap.add_argument("--db", default="corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"cadences: {build_cadences(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
