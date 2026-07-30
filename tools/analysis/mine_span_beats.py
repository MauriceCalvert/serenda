"""Mine beat-valued `span_beats` per figure from the DB (item 3 / finding #0166).

The `.txt`-based item-1 miner ships `notes_per_run` because the `.txt` has no offsets; this closes
the gap by reading offsets from the DB (db_structured) and measuring each figure's gesture span in
quarter-note beats. DETECT-style: classify every voice-bar, collect the offset-bearing runs per
figure, band them. Writes runs/<workset>/span_beats.json.

  python tools/analysis/mine_span_beats.py --workset wtc_prelude --corpus <dir>
"""
from __future__ import annotations

import argparse
import collections
import json
import os
from pathlib import Path

import analysis
from analysis.device import figure_measure
from analysis.device.db_structured import structured
from analysis.device.device_probe import guess_key
from analysis.device.figure_shapes import classify
from analysis.io.corpus_reader import open_ro
from analysis.io.reader import load_any
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


def mine(conn, ids: list) -> dict:
    """{figure: [lo,hi] span_beats} over the pieces, from offset-bearing DB decorations."""
    runs: dict = collections.defaultdict(list)
    for pid in ids:
        tonic, mode = guess_key(load_any(conn, pid).rows)
        deco = structured(conn, pid, tonic, mode)
        for voices in deco.bars.values():
            for toks in voices.values():
                for figure, got in classify(toks).items():
                    if figure != "unclaimed":
                        runs[figure] += got
    return {v: figure_measure.span_beats(got) for v, got in sorted(runs.items())}


def run(sl: Slice, db_path: str) -> dict:
    conn = open_ro(db_path)
    return mine(conn, sorted(select_movements(conn, sl).values()))


if __name__ == "__main__":                               # CLI entry (L016: print only here)
    ap = argparse.ArgumentParser(description="Mine beat-valued span_beats per figure (#0166).")
    ap.add_argument("--name", default="all", help="label for the slice and its run dir")
    ap.add_argument("--db", default=DEFAULT_DB, help=f"corpus DB (default: {DEFAULT_DB})")
    ap.add_argument("--corpus", default=default_corpus())
    add_slice_args(ap)
    ns = ap.parse_args()
    _sb = run(slice_from_ns(ns, name=ns.name), os.path.join(ns.corpus, ns.db))
    _out = _PKG / "runs" / ns.name / "span_beats.json"
    _out.parent.mkdir(parents=True, exist_ok=True)
    _out.write_text(json.dumps(_sb, indent=1), encoding="utf-8")
    print(f"wrote {_out}")
    for _v, _b in _sb.items():
        print(f"  {_v:14s} span_beats={_b}")
