"""CLI entry for ``analysis.piece.piece_digest`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/piece/piece_digest.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import os
import sys
from analysis.io.corpus_reader import Piece, open_ro, pitch_name
from analysis.io.selection import DEFAULT_DB, default_corpus

from analysis.piece.piece_digest import digest


def main() -> None:
    ap = argparse.ArgumentParser(description="Form-agnostic structural digest of one piece.")
    ap.add_argument("--db", required=True, help="DB filename under --corpus, e.g. canonical.db")
    ap.add_argument("--id", required=True, type=int,
                    help="movement id (canonical schema) or piece id (legacy schema)")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    ap.add_argument("--out", default="", help="write here instead of stdout")
    args = ap.parse_args()
    conn = open_ro(os.path.join(args.corpus, args.db))
    text = digest(conn, args.id)
    if not args.out:
        sys.stdout.write(text)
        return
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(text)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
