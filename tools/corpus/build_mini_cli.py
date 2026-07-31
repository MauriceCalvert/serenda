"""CLI entry for ``corpus.tools.build_mini`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/build_mini.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import argparse
import logging

from corpus.tools.build_mini import build_mini


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src")
    parser.add_argument("dst")
    parser.add_argument("--pieces", type=int, default=50)
    parser.add_argument("--notes", type=int, default=50)
    parser.add_argument("--like", action="append", default=None)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    build_mini(args.src, args.dst, args.pieces, args.notes, args.like, args.seed)


if __name__ == "__main__":
    main()
