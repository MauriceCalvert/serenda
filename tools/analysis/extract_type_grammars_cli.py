"""CLI entry for ``analysis.device.extract_type_grammars`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/device/extract_type_grammars.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
from pathlib import Path
from analysis.io.selection import DEFAULT_DB, default_corpus

from analysis.device.extract_type_grammars import _DEFAULT_DISCOVERY, _DEFAULT_OUT_DIR, _REPO, build_grammars


def main() -> list[str]:
    ap = argparse.ArgumentParser(description="Per-type device-schedule grammars from a discovery.")
    ap.add_argument("--discovery", type=Path, default=_DEFAULT_DISCOVERY,
                    help=f"Part-2 discovery JSON (default: {_DEFAULT_DISCOVERY.name} for bach_prelude)")
    ap.add_argument("--corpus", default=default_corpus(),
                    help="corpus dir with the (gitignored) DBs; from a worktree point at "
                         "the main checkout's corpus/")
    ap.add_argument("--db", default=DEFAULT_DB,
                    help=f"corpus DB filename (default: {DEFAULT_DB}); must be the corpus the "
                         f"--discovery was derived from, and is checked piece-by-piece")
    ap.add_argument("--out-dir", type=Path, default=_DEFAULT_OUT_DIR,
                    help=f"grammar output dir (default: {_DEFAULT_OUT_DIR.relative_to(_REPO)})")
    ns = ap.parse_args()
    return build_grammars(discovery=ns.discovery, corpus_dir=ns.corpus, db=ns.db,
                          out_dir=ns.out_dir)


if __name__ == "__main__":
    for _line in main():
        print(_line)
