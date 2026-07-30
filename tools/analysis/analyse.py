"""Single-pass analyser (item 3): DB -> decorate -> DETECT -> the discovery schema.

The deterministic replacement for the model-discovery Workflow. For one piece: infer the key,
decorate (device_probe), parse (decorated_read), DETECT (detect.detect_piece) -> a discovery-schema
dict. For a slice: map over its movements and write a detected `discovery_raw.json`
(byte-compatible with the model's), which `device_relations_cli`/`extract_type_grammars` then turn
into a grammar -- no model step. The heavy `total_bars` lives downstream in relations (batch it
there for scale).

  python tools/analysis/analyse.py --piece 480 --corpus <dir>       # one-movement smoke
  python tools/analysis/analyse.py --catalog BWV --numbers 846      # a catalogue slice
  python tools/analysis/analyse.py --name all                       # the whole corpus

`--db` selects the corpus for both routes and defaults to canonical.db. bach.db is retired
read-only and its mined artefacts are FROZEN (canonical_corpus_spec.md section 12) -- do not
re-mine from it.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import analysis
from analysis.device.detect import detect_piece
from analysis.device.device_probe import decorate, guess_key
from analysis.device.decorated_read import parse
from analysis.io.corpus_reader import open_ro
from analysis.io.membership import assert_pieces_present
from analysis.io.reader import load_any
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


def analyse_piece(conn, pid: int) -> dict:
    """DB piece id -> the DETECTed discovery-schema dict (decorate is deterministic)."""
    tonic, mode = guess_key(load_any(conn, pid).rows)
    return detect_piece(parse(decorate(conn, pid, tonic, mode)))


def run(sl: Slice, db_path: str) -> list:
    """DETECT every movement of a slice -> the discovery-schema list (model drop-in)."""
    conn = open_ro(db_path)
    ids = sorted(select_movements(conn, sl).values())
    return [analyse_piece(conn, pid) for pid in ids]


if __name__ == "__main__":                               # CLI entry (L016: print only here)
    ap = argparse.ArgumentParser(description="Single-pass DETECT analyser (item 3).")
    ap.add_argument("--name", default="all", help="label for the slice and its run dir")
    ap.add_argument("--piece", type=int, default=None)
    ap.add_argument("--corpus", default=default_corpus())
    ap.add_argument("--db", default=DEFAULT_DB, help=f"corpus DB (default: {DEFAULT_DB})")
    add_slice_args(ap)
    ns = ap.parse_args()
    if ns.piece is not None:
        _conn = open_ro(os.path.join(ns.corpus, ns.db))
        assert_pieces_present(_conn, [ns.piece], db_label=ns.db, source=f"--piece {ns.piece}")
        print(json.dumps(analyse_piece(_conn, ns.piece), indent=1))
    else:
        _pieces = run(slice_from_ns(ns, name=ns.name), os.path.join(ns.corpus, ns.db))
        _out = _PKG / "runs" / ns.name / "detected_raw.json"
        _out.parent.mkdir(parents=True, exist_ok=True)
        _out.write_text(json.dumps(_pieces, indent=1), encoding="utf-8")
        print(f"DETECTed {len(_pieces)} pieces -> {_out}")
