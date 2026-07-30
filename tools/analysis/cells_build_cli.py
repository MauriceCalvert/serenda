"""CLI entry for ``analysis.interpret.cells_build`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/interpret/cells_build.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import sys
from analysis.interpret import cells, cells_schema

from analysis.interpret.cells_build import build_cells


def main() -> None:
    ap = argparse.ArgumentParser(description="Tier-2 mined-cell vocabulary for bach_clean.db")
    ap.add_argument("--db", default="corpus/bach_clean.db")
    ap.add_argument("--run-date", required=True)
    args = ap.parse_args()
    sys.stdout.write(f"cells: {build_cells(args.db, args.run_date)}\n")


if __name__ == "__main__":
    main()
