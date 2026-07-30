"""CLI entry for ``corpus.tools.setmetadata`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/setmetadata.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import argparse
import logging

from corpus.tools.setmetadata import _CORPUS, set_meta_data


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Set inferred key / transposition / polyphony metadata on vendored corpus DB(s)."
    )
    parser.add_argument(
        'database', nargs='+',
        help="corpus DB name(s) under the corpus dir (e.g. telemann vivaldi)",
    )
    parser.add_argument('--corpus', default=_CORPUS, help="corpus dir (default: <repo>/corpus)")
    args = parser.parse_args()
    for name in args.database:
        set_meta_data(name, args.corpus)
