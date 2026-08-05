"""CLI entry for ``analysis.run`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/run.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import os
from analysis.io.selection import (DEFAULT_DB, add_slice_args, default_corpus,
                                   slice_from_ns)

from analysis.run import prepare
from analysis.workflow_args import args_path
from analysis.workflow_sample import SAMPLE_CAP


def main() -> None:
    ap = argparse.ArgumentParser(description="Prepare workflow args for a corpus slice.")
    ap.add_argument("--name", default="all", help="label for the run dir and payload")
    ap.add_argument("--db", default=DEFAULT_DB, help="corpus DB filename")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", default=None,
                    help="the slice's data dir (default data/mined/<name>)")
    ap.add_argument("--limit", type=int, default=128, help="opening window in notes")
    ap.add_argument("--sample", type=int, default=None,
                    help=f"movements the agent phase profiles (default {SAMPLE_CAP}); "
                         f"0 = the whole roster")
    add_slice_args(ap)
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = args.out or os.path.join(here, "runs", args.name)
    os.makedirs(out_dir, exist_ok=True)
    # `prepare` writes args.json under `out_dir` and validates it; this driver used to
    # serialise the payload a second time, one directory level away from where the engine
    # put it, so the standalone leg and the engine leg disagreed about the layout.
    payload = prepare(slice_from_ns(args, name=args.name),
                      os.path.join(args.corpus, args.db), out_dir, limit=args.limit,
                      sample=args.sample)
    print(f"prepared {len(payload['feats'])} pieces "
          f"({len(payload['sample'])} sampled for the agent phase) "
          f"-> {args_path(out_dir)}")


if __name__ == "__main__":
    main()
