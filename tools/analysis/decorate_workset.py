"""DECORATE every piece of a work-set (device-analyser Part 1, batched).

Resolves the work-set exactly as run.py does (analysis.io.worksets, never a
hardcoded DB path), decorates each chosen piece with device_probe.decorate over
the work-set's own corpus connection, and writes one decorated text file per
index under analysis/discovery/<workset>/decorated/. Deterministic -- the auto
key+mode comes from device_probe.guess_key. This is the reusable Part-1 batch the
discovery re-run (the model Part-2 pass) and figure-recipe mining (item 1) read.

  python tools/analysis/decorate_workset.py --workset wtc_prelude [--corpus <dir>]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import analysis
from analysis.device.device_probe import decorate, guess_key
from analysis.io.corpus_reader import load_piece, open_ro
from analysis.io.worksets import default_corpus, load_workset, select_workset, workset_path

_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


def out_dir(workset_name: str) -> Path:
    """The decorated-text directory for a work-set, under the committed discovery tree."""
    return _PKG / "discovery" / workset_name / "decorated"


def decorate_workset(workset_name: str, corpus_dir: str) -> dict[int, str]:
    """Decorate every piece of *workset_name*; write <idx>.txt files; return {idx: path}."""
    ws = load_workset(workset_path(workset_name))
    conn = open_ro(str(Path(corpus_dir) / ws.db))
    chosen = select_workset(conn, ws)
    assert chosen, f"work-set {workset_name}: empty selection; nothing to decorate"
    dest = out_dir(workset_name)
    dest.mkdir(parents=True, exist_ok=True)
    written: dict[int, str] = {}
    for idx, pid in sorted(chosen.items()):
        tonic_name, mode = guess_key(load_piece(conn, pid).rows)
        text = decorate(conn, pid, tonic_name, mode)
        path = dest / f"{idx}.txt"
        path.write_text(text, encoding="utf-8")
        written[idx] = str(path)
    return written


def main() -> None:
    ap = argparse.ArgumentParser(description="Decorate every piece of a work-set (Part 1).")
    ap.add_argument("--workset", required=True, help="descriptor under analysis/worksets/")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    args = ap.parse_args()
    written = decorate_workset(args.workset, args.corpus)
    print(f"decorated {len(written)} pieces -> {out_dir(args.workset)}", file=sys.stdout)


if __name__ == "__main__":
    main()
