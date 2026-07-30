"""CLI entry for ``analysis.form.form_digest`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/form/form_digest.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import os
import sys
from analysis.io.corpus_reader import open_ro, voices
from analysis.io.selection import (DEFAULT_DB, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

from analysis.form.form_digest import digest


def main() -> None:
    ap = argparse.ArgumentParser(description="Whole-piece form digests for a corpus slice.")
    ap.add_argument("--name", default="all", help="label for the slice")
    ap.add_argument("--db", default=DEFAULT_DB, help="corpus DB filename")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", required=True, help="output dir; one <index>.txt per piece")
    add_slice_args(ap)
    args = ap.parse_args()
    conn = open_ro(os.path.join(args.corpus, args.db))
    chosen = select_movements(conn, slice_from_ns(args, name=args.name))
    os.makedirs(args.out, exist_ok=True)
    for i, pid in sorted(chosen.items()):
        with open(os.path.join(args.out, f"{i}.txt"), "w", encoding="utf-8") as handle:
            handle.write(digest(conn, i, pid))
    print(f"wrote {len(chosen)} digests to {args.out}")


if __name__ == "__main__":
    main()
