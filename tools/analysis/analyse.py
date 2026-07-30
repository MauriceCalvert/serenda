"""Single-pass analyser (item 3): DB -> decorate -> DETECT -> the discovery schema.

The deterministic replacement for the model-discovery Workflow. For one piece: infer the key,
decorate (device_probe), parse (decorated_read), DETECT (detect.detect_piece) -> a discovery-schema
dict. For a workset: map over its pieces and write a detected `discovery_raw.json` (byte-compatible
with the model's), which `device_relations_cli`/`extract_type_grammars` then turn into a grammar --
no model step. The heavy `total_bars` lives downstream in relations (batch it there for scale).

  python tools/analysis/analyse.py --piece 1744 --corpus <dir>      # one-piece smoke
  python tools/analysis/analyse.py --workset wtc_prelude --corpus <dir>
  python tools/analysis/analyse.py --piece 1744 --db canonical.db  # once it lands

`--db` applies to the --piece route only: a work-set names its own DB, which is the
single source of that truth (repoint the work-set, not the tool). bach.db is retired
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
from analysis.io.corpus_reader import assert_pieces_present, load_piece, open_ro
from analysis.io.worksets import (DEFAULT_DB, default_corpus, load_workset, select_workset,
                                  workset_path)

_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


def analyse_piece(conn, pid: int) -> dict:
    """DB piece id -> the DETECTed discovery-schema dict (decorate is deterministic)."""
    tonic, mode = guess_key(load_piece(conn, pid).rows)
    return detect_piece(parse(decorate(conn, pid, tonic, mode)))


def run(workset: str, corpus_dir: str) -> list:
    """DETECT every piece of a workset -> the discovery-schema list (model-discovery drop-in)."""
    ws = load_workset(workset_path(workset))
    conn = open_ro(os.path.join(corpus_dir, ws.db))
    ids = sorted(select_workset(conn, ws).values())
    return [analyse_piece(conn, pid) for pid in ids]


if __name__ == "__main__":                               # CLI entry (L016: print only here)
    ap = argparse.ArgumentParser(description="Single-pass DETECT analyser (item 3).")
    ap.add_argument("--workset", default=None)
    ap.add_argument("--piece", type=int, default=None)
    ap.add_argument("--corpus", default=default_corpus())
    ap.add_argument("--db", default=DEFAULT_DB,
                    help=f"corpus DB filename for --piece (default: {DEFAULT_DB}); a "
                         f"--workset names its own DB and ignores this")
    ns = ap.parse_args()
    if ns.piece is not None:
        _conn = open_ro(os.path.join(ns.corpus, ns.db))
        assert_pieces_present(_conn, [ns.piece], db_label=ns.db, source=f"--piece {ns.piece}")
        print(json.dumps(analyse_piece(_conn, ns.piece), indent=1))
    else:
        assert ns.workset, "give --piece <id> or --workset <name>"
        _pieces = run(ns.workset, ns.corpus)
        _out = _PKG / "runs" / ns.workset / "detected_raw.json"
        _out.parent.mkdir(parents=True, exist_ok=True)
        _out.write_text(json.dumps(_pieces, indent=1), encoding="utf-8")
        print(f"DETECTed {len(_pieces)} pieces -> {_out}")
