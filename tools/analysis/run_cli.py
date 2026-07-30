"""CLI entry for ``analysis.run`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/run.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import json
import os
import sys
from analysis.io.worksets import default_corpus, load_workset, select_workset, workset_path

from analysis.run import _write, prepare


def main() -> None:
    ap = argparse.ArgumentParser(description="Prepare workflow args for a work-set.")
    ap.add_argument("--workset", required=True, help="descriptor under analysis/worksets/")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", default=None, help="run dir (default analysis/runs/<workset>)")
    ap.add_argument("--limit", type=int, default=128, help="opening window in notes")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = args.out or os.path.join(here, "runs", args.workset)
    os.makedirs(out_dir, exist_ok=True)
    payload = prepare(args.workset, args.corpus, out_dir, limit=args.limit)
    args_path = _write(os.path.join(out_dir, "args.json"),
                       json.dumps(payload, indent=2))
    print(f"prepared {len(payload['feats'])} pieces -> {args_path}")


if __name__ == "__main__":
    main()
