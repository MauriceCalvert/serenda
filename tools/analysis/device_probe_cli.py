"""CLI entry for ``analysis.device.device_probe`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/device/device_probe.py; the callables it drives
stay there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import argparse
import os
from analysis.io.corpus_reader import Row, open_ro
from analysis.io.membership import assert_pieces_present
from analysis.io.selection import DEFAULT_DB, default_corpus

from analysis.device.device_probe import decorate, piece_key


if __name__ == "__main__":                               # CLI entry (L016: print only here)
    _ap = argparse.ArgumentParser(description="Device analyser Part 1: DECORATE one piece.")
    _ap.add_argument("piece_id", type=int)
    _ap.add_argument("tonic", nargs="?", default=None,
                     help="tonic e.g. A; omit to take the corpus's stated home key")
    _ap.add_argument("mode", nargs="?", default=None,
                     help="major|minor; omit to take the corpus's stated home key")
    _ap.add_argument("--corpus", default=default_corpus(),
                     help="corpus dir with the (gitignored) DBs; from a worktree point at "
                          "the main checkout's corpus/")
    _ap.add_argument("--db", default=DEFAULT_DB,
                     help=f"corpus DB filename (default: {DEFAULT_DB}). The device catalogue "
                          f"was mined from {DEFAULT_DB}, whose timing is unrepaired (#0201); "
                          f"point this at the clean corpus by NAME, never by renaming it")
    _ns = _ap.parse_args()
    _conn = open_ro(os.path.join(_ns.corpus, _ns.db))
    assert_pieces_present(_conn, [_ns.piece_id], db_label=_ns.db, source=f"--piece {_ns.piece_id}")
    if _ns.mode is None:
        _tonic, _mode = piece_key(_conn, _ns.piece_id)
    else:
        _tonic, _mode = _ns.tonic, _ns.mode
    print(decorate(_conn, _ns.piece_id, _tonic, _mode))
