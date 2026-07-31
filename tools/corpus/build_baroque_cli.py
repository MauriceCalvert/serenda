"""CLI entry for ``corpus.tools.build_baroque`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/build_baroque.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import argparse
import logging

from corpus.tools.build_baroque import _CORPUS, build_baroque


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Extract Baroque contemporaries from all.db.")
    parser.add_argument("all_db", help="path to all.db (lives outside serenda)")
    parser.add_argument("--corpus", default=_CORPUS, help="output corpus dir (default: <repo>/corpus)")
    parser.add_argument("--notes", type=int, default=None,
                        help="opening notes per piece; omit for full pieces (default: full)")
    args = parser.parse_args()
    build_baroque(args.all_db, args.corpus, args.notes)
