"""CLI entry for ``corpus.tools.build_samples`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/corpus/tools/build_samples.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

import argparse
import logging

from corpus.tools.build_samples import _COMPOSERS, _CORPUS, _LIMIT, _SAMPLES, _SAMPLES_FULL, build_composer


# A CLI owns its logger; borrowing the library's would file this script's output
# under the library's name.
logger: logging.Logger = logging.getLogger(__name__)

def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Generate per-piece .note+.mid samples by composer.")
    parser.add_argument("--corpus", default=_CORPUS, help="corpus dir (default: <repo>/corpus)")
    parser.add_argument("--samples", default=None,
                        help="output dir (default: repo-root/samples, or samples_full with --full)")
    parser.add_argument("--limit", type=int, default=_LIMIT,
                        help="notes per piece (default: 128; 0 = unlimited, same as --full)")
    parser.add_argument("--full", action="store_true",
                        help="every note per piece (full pieces) -> samples_full/, for whole-piece analysis")
    parser.add_argument("--piece", type=int, default=None,
                        help="extract a single piece by its DB id (requires exactly one composer)")
    parser.add_argument("--db", default=None,
                        help="corpus DB filename, overriding <composer>.db (requires exactly one "
                             "composer). Use it to sample a corpus by its own NAME, e.g. "
                             "--db canonical.db bach once the canonical corpus lands; never "
                             "rename a DB to be found (#0200)")
    parser.add_argument("composers", nargs="*", default=list(_COMPOSERS),
                        help=f"composers (default: {', '.join(_COMPOSERS)})")
    args = parser.parse_args()
    composers = args.composers or list(_COMPOSERS)
    full = args.full or args.limit == 0
    assert full or args.limit > 0, f"--limit must be > 0, or 0/--full for unlimited; got {args.limit}"
    assert args.piece is None or len(composers) == 1, \
        f"--piece needs exactly one composer (piece ids are per-db); got {composers}"
    assert args.db is None or len(composers) == 1, \
        f"--db names ONE database, so it needs exactly one composer; got {composers}"
    limit = None if full else args.limit
    samples_dir = args.samples or (_SAMPLES_FULL if full else _SAMPLES)
    total = sum(build_composer(args.corpus, samples_dir, c, limit, args.piece, args.db)
                for c in composers)
    logger.info("done: %d piece(s) across %d composer(s) -> %s", total, len(composers), samples_dir)


if __name__ == "__main__":
    main()
