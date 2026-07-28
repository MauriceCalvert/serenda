"""CLI for the device-analyser Part-3 RELATIONS move (banalyser harness).

Resolves the corpus DB via `analysis.io.worksets` exactly as `run.py` (never a hardcoded path) and,
with `--workset`, subsets the Part-2 discovery JSON to that set's pieces before handing the pure
`device_relations.grammar` the pieces + an open connection. Emits the grammar report + a
`grammar.json`.

  # the whole discovery:
  python -m analysis.device.device_relations_cli --discovery analysis/discovery/bach_prelude/discovery_raw.json
  # subset to a work-set (from a worktree, point --corpus at the main checkout's gestures/corpus):
  python -m analysis.device.device_relations_cli --workset wtc_prelude \
      --discovery analysis/discovery/bach_prelude/discovery_raw.json --corpus <corpus_dir>
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys

from analysis.io.corpus_reader import assert_pieces_present, open_ro
from analysis.device.device_relations import grammar
from analysis.io.worksets import (DEFAULT_DB, default_corpus, load_workset, select_workset,
                                  workset_path)


def report(g: dict) -> str:
    """Render the schedule + figure-order tables of a grammar dict as a printable report."""
    lines = ["== SCHEDULE: device -> device (prob, n); START/END bracket the piece =="]
    for a in ["START", "D.imitate", "D.trade", "D.sequence.down", "D.pedal", "D.modulate",
              "D.solo", "D.close"]:
        if a in g["schedule"]:
            top = "  ".join(f"{b}={pr}" for b, pr, _ in g["schedule"][a][:4])
            lines.append(f"  {a:16s} -> {top}")
    lines.append("\n== FIGURE-ORDER within each device (mean rel-pos 0=start..1=end) ==")
    for dn in ("D.imitate", "D.trade", "D.sequence.down", "D.pedal", "D.close"):
        if dn in g["figure_order"]:
            seq = " -> ".join(f"{vn.replace('V.','')}@{pos}" for vn, pos, _ in g["figure_order"][dn])
            lines.append(f"  {dn:16s}: {seq}")
    return "\n".join(lines)


def _subset_to_workset(pieces: list[dict], workset_name: str, corpus_dir: str,
                       ) -> "tuple[list[dict], sqlite3.Connection]":
    """Open the work-set's corpus DB (resolved as run.py does) and keep only the discovery pieces
    whose piece_id is in the work-set's selection. Fails loud if the two do not intersect."""
    ws = load_workset(workset_path(workset_name))
    conn = open_ro(os.path.join(corpus_dir, ws.db))
    ids = set(select_workset(conn, ws).values())
    kept = [p for p in pieces if p.get("piece_id") in ids]
    assert kept, (
        f"no discovery piece intersects work-set {workset_name!r} ({len(ids)} pieces): the "
        f"discovery JSON covers a different set; run Part 1/2 over this work-set first"
    )
    return kept, conn


def main() -> None:
    ap = argparse.ArgumentParser(description="Device analyser Part 3: discovery JSON -> grammar.")
    ap.add_argument("--discovery", required=True,
                    help="Part-2 discovery JSON (figures/devices/rules + bars per piece)")
    ap.add_argument("--workset", default=None,
                    help="subset the discovery to this work-set's pieces (analysis/worksets/)")
    ap.add_argument("--corpus", default=default_corpus(),
                    help="corpus dir with the (gitignored) DBs; from a worktree point at the "
                         "main checkout's gestures/corpus")
    ap.add_argument("--db", default=DEFAULT_DB,
                    help=f"corpus DB filename when --workset is omitted, and it must be the "
                         f"corpus the --discovery was derived from (default: {DEFAULT_DB})")
    ap.add_argument("--out", default=None, help="grammar.json output path (default beside --discovery)")
    args = ap.parse_args()
    pieces = json.load(open(args.discovery, encoding="utf-8"))
    if args.workset is not None:
        pieces, conn = _subset_to_workset(pieces, args.workset, args.corpus)
        print(f"work-set {args.workset}: {len(pieces)} discovery pieces", file=sys.stdout)
    else:
        conn = open_ro(os.path.join(args.corpus, args.db))
        # Same join as extract_type_grammars (discovery.piece_id -> DB), same gate: without
        # --workset nothing has intersected the two, so absence must be named here.
        assert_pieces_present(conn, [int(p["piece_id"]) for p in pieces],
                              db_label=args.db, source=f"discovery {os.path.basename(args.discovery)}")
    g = grammar(pieces, conn)
    print(report(g), file=sys.stdout)
    out = args.out or args.discovery.replace("discovery_raw.json", "grammar.json")
    json.dump(g, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"\ngrammar written: {out}", file=sys.stdout)


if __name__ == "__main__":
    main()
