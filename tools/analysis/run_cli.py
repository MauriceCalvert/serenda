"""CLI entry for ``analysis.run`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/run.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import json
import os
import sys
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

from analysis.run import _write, prepare


def main() -> None:
    ap = argparse.ArgumentParser(description="Prepare workflow args for a corpus slice.")
    ap.add_argument("--name", default="all", help="label for the run dir and payload")
    ap.add_argument("--db", default=DEFAULT_DB, help="corpus DB filename")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", default=None,
                    help="the slice's data dir (default data/mined/<name>)")
    ap.add_argument("--limit", type=int, default=128, help="opening window in notes")
    add_slice_args(ap)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = args.out or os.path.join(here, "runs", args.name)
    os.makedirs(out_dir, exist_ok=True)
    payload = prepare(slice_from_ns(args, name=args.name),
                      os.path.join(args.corpus, args.db), out_dir, limit=args.limit)
    args_path = _write(os.path.join(out_dir, "args.json"),
                       json.dumps(payload, indent=2))
    print(f"prepared {len(payload['feats'])} pieces -> {args_path}")


if __name__ == "__main__":
    main()
