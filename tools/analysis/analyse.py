"""Single-pass analyser (item 3): DB -> decorate -> DETECT -> the discovery schema.

The deterministic replacement for the model-discovery Workflow. For one piece: infer the key,
decorate (device_probe), parse (decorated_read), DETECT (detect.detect_piece) -> a discovery-schema
dict; the two callables live in `analysis.device.detect_slice` (A010). For a slice: map over its
movements and write a detected `discovery_raw.json`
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
from analysis.device.detect_slice import analyse_piece, run
from analysis.device.discovery_io import write_discovery
from analysis.io.corpus_provenance import stamp_of
from analysis.io.corpus_reader import open_ro
from analysis.io.membership import assert_pieces_present
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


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
        _db_path = os.path.join(ns.corpus, ns.db)
        _pieces = run(slice_from_ns(ns, name=ns.name), _db_path)
        _out = _PKG / "runs" / ns.name / "detected_raw.json"
        _out.parent.mkdir(parents=True, exist_ok=True)
        # STAMPED, through the writer `analysis_engine` phase 6 already uses (#0201). This
        # tool emitted a BARE LIST -- the legacy shape -- so every consumer that checks
        # provenance refused its discoveries, which is every one of them since the gate
        # landed. Two producers of one artefact, one stamped and one not, and the unstamped
        # one is the tool a person reaches for: it is where #0204's regeneration died.
        write_discovery(_out, pieces=_pieces,
                        stamp=stamp_of(open_ro(_db_path), _db_path))
        print(f"DETECTed {len(_pieces)} pieces -> {_out}")
