"""CLI entry for ``corpus.tools.ensure_vpiece`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/ensure_vpiece.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import argparse
import logging
import os

from corpus.tools.ensure_vpiece import _CORPUS, _REFERENCE, ensure_corpus


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Ensure vPiece on every corpus DB.")
    parser.add_argument("--corpus", default=_CORPUS, help="corpus dir (default: <repo>/corpus)")
    parser.add_argument(
        "--reference", default=os.path.join(_CORPUS, f"{_REFERENCE}.db"),
        help="reference DB to copy views/tables from (default: corpus/bach.db)",
    )
    args = parser.parse_args()
    ensure_corpus(args.corpus, args.reference)
