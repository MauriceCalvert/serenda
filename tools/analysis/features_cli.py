"""CLI entry for ``analysis.features.features`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/features/features.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import json
import os
import sys
from dataclasses import asdict
from analysis.io.corpus_reader import Row, dur_name, open_ro, voices
from analysis.io.selection import (DEFAULT_DB, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

from analysis.features.features import features


def main() -> None:
    ap = argparse.ArgumentParser(description="Feature table for a corpus slice.")
    ap.add_argument("--name", default="all", help="label for the slice")
    ap.add_argument("--db", default=DEFAULT_DB, help="corpus DB filename")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--limit", type=int, default=128, help="opening window in notes; 0 = whole piece")
    ap.add_argument("--json", default=None)
    add_slice_args(ap)
    args = ap.parse_args()
    sl = slice_from_ns(args, name=args.name)
    conn = open_ro(os.path.join(args.corpus, args.db))
    chosen = select_movements(conn, sl)
    feats = [features(conn, i, pid, limit=args.limit, roles=sl.voice_roles)
             for i, pid in sorted(chosen.items())]
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump([asdict(f) for f in feats], handle, indent=2)
    print(f"{len(feats)} pieces from slice {sl.name}"
          + (f" -> {args.json}" if args.json else ""))


if __name__ == "__main__":
    main()
