"""CLI entry for ``analysis.gesture.gesture_mine`` (A010: src/ is library code, entry
points live here).

IT TAKES A SLICE (#0260). #0228 threaded `movements` into `mine_composer` so the ENGINE
could mine a family, and this caller was left behind -- so the route that writes the FULL
grammar could only ever mine the whole corpus, while the route that could take a slice
wrote 1% of what it mined. There was no way to obtain a slice's gesture vocabulary at all.

    tools\\analysis\\gesture_mine_cli.py --out g.yaml --genre allemande
    tools\\analysis\\gesture_mine_cli.py --out g.yaml --work-genre prelude-and-fugue --ordinals 1

`--name` labels the emitted grammar and defaults to a description of the slice; it is a
NAMING argument and never a filter, which is the distinction #0228 was about.
"""
from __future__ import annotations

import argparse
import logging
import os

from analysis.gesture.gesture_mine import mine_composer, save_grammar
from analysis.io.corpus_reader import open_ro
from analysis.io.selection import (DEFAULT_DB, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

logger = logging.getLogger(__name__)


def main() -> int:
    ap = argparse.ArgumentParser(description="Mine a slice's gesture grammar to YAML.")
    ap.add_argument("--out", required=True, help="target .yaml path")
    ap.add_argument("--name", default="", help="label for the emitted grammar")
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--corpus", default=default_corpus())
    add_slice_args(ap)
    ns = ap.parse_args()
    db_path = os.path.join(ns.corpus, ns.db)
    label = ns.name or (ns.genre or ns.work_genre or ns.catalog or "corpus")
    sl = slice_from_ns(ns, name=label)
    # A slice that names NOTHING is the whole corpus, and `movements=None` is how
    # `mine_composer` is told so -- which is not the same as an empty tuple, and the
    # difference decides whether an empty mine is a legal zero or a broken corpus.
    named = any((sl.catalog, sl.numbers, sl.ordinals, sl.genre, sl.work_genre, sl.limit,
                 sl.max_actuators))
    movements = None
    if named:
        conn = open_ro(db_path)
        movements = tuple(sorted(select_movements(conn, sl).values()))
        conn.close()
    grammar = mine_composer(db_path, label, movements=movements)
    save_grammar(grammar, ns.out)
    logger.info("mined %s: %d piece(s) from %s -> %s", label, grammar["pieces"],
                "the whole corpus" if movements is None else f"{len(movements)} movements",
                ns.out)
    return 0


if __name__ == "__main__":                       # CLI entry (L016: output only here)
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    raise SystemExit(main())
