"""DECORATE every piece of a corpus slice (device-analyser Part 1, batched).

Resolves the slice exactly as run.py does (analysis.io.selection, never a
hardcoded DB path), decorates each chosen piece with device_probe.decorate over
that slice's own corpus connection, and writes one decorated text file per
index under analysis/discovery/<name>/decorated/. Deterministic -- the auto
key+mode comes from device_probe.guess_key. This is the reusable Part-1 batch the
discovery re-run (the model Part-2 pass) and figure-recipe mining (item 1) read.

  python tools/analysis/decorate_workset.py --name wtc_prelude [--corpus <dir>]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import analysis
from analysis.device.device_probe import decorate, guess_key
from analysis.io.corpus_reader import open_ro
from analysis.io.reader import load_any
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)

_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


def out_dir(name: str) -> Path:
    """The decorated-text directory for a slice, under the committed discovery tree."""
    return _PKG / "discovery" / name / "decorated"


def decorate_slice(sl: Slice, db_path: str) -> dict[int, str]:
    """Decorate every movement of *sl*; write <idx>.txt files; return {idx: path}."""
    conn = open_ro(db_path)
    chosen = select_movements(conn, sl)
    dest = out_dir(sl.name)
    dest.mkdir(parents=True, exist_ok=True)
    written: dict[int, str] = {}
    for idx, pid in sorted(chosen.items()):
        tonic_name, mode = guess_key(load_any(conn, pid).rows)
        text = decorate(conn, pid, tonic_name, mode)
        path = dest / f"{idx}.txt"
        path.write_text(text, encoding="utf-8")
        written[idx] = str(path)
    return written


def main() -> None:
    ap = argparse.ArgumentParser(description="Decorate every movement of a slice (Part 1).")
    ap.add_argument("--name", default="all", help="label for the slice and its output dir")
    ap.add_argument("--db", default=DEFAULT_DB, help=f"corpus DB (default: {DEFAULT_DB})")
    ap.add_argument("--corpus", default=default_corpus(), help="corpus dir (gitignored DBs)")
    add_slice_args(ap)
    args = ap.parse_args()
    written = decorate_slice(slice_from_ns(args, name=args.name),
                             str(Path(args.corpus) / args.db))
    print(f"decorated {len(written)} pieces -> {out_dir(args.name)}", file=sys.stdout)


if __name__ == "__main__":
    main()
