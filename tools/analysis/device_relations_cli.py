"""CLI for the device-analyser Part-3 RELATIONS move (banalyser harness).

Resolves the corpus DB via `analysis.io.selection` exactly as `run.py` (never a hardcoded path) and,
with `--name`, subsets the discovery JSON to that slice's movements before handing the pure
`device_relations.grammar` the pieces + an open connection. Emits the grammar report + a
`grammar.json`.

`--discovery` is required and has no default: the committed `analysis/discovery/<workset>/` trees
were deleted with the corpus rebuild (their piece ids addressed the retired bach.db).
`tools/analysis/analyse.py` DETECTs a slice of canonical.db and writes a discovery-schema JSON at
`src/analysis/runs/<label>/detected_raw.json`.

  # the whole discovery:
  python tools/analysis/device_relations_cli.py --discovery src/analysis/runs/<label>/detected_raw.json
  # subset to a slice (from a worktree, point --corpus at the main checkout's corpus/):
  python tools/analysis/device_relations_cli.py --name <slice> --catalog BWV \
      --discovery src/analysis/runs/<label>/detected_raw.json --corpus <corpus_dir>
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys

from analysis.io.corpus_reader import open_ro
from analysis.io.membership import assert_pieces_present
from analysis.device.device_relations import grammar
from analysis.io.selection import (DEFAULT_DB, Slice, add_slice_args, default_corpus,
                                   select_movements, slice_from_ns)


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


def _subset_to_slice(pieces: list[dict], sl: Slice, db_path: str,
                     ) -> "tuple[list[dict], sqlite3.Connection]":
    """Open the corpus DB and keep only the discovery pieces whose piece_id is in the
    slice's selection. Fails loud if the two do not intersect."""
    conn = open_ro(db_path)
    ids = set(select_movements(conn, sl).values())
    kept = [p for p in pieces if p.get("piece_id") in ids]
    assert kept, (
        f"no discovery piece intersects slice {sl.name!r} ({len(ids)} movements): the "
        f"discovery JSON covers a different set; run Part 1/2 over this slice first"
    )
    return kept, conn


def main() -> None:
    ap = argparse.ArgumentParser(description="Device analyser Part 3: discovery JSON -> grammar.")
    ap.add_argument("--discovery", required=True,
                    help="Part-2 discovery JSON (figures/devices/rules + bars per piece)")
    ap.add_argument("--name", default=None,
                    help="subset the discovery to this slice's movements")
    ap.add_argument("--corpus", default=default_corpus(),
                    help="corpus dir with the (gitignored) DBs; from a worktree point at the "
                         "main checkout's corpus")
    ap.add_argument("--db", default=DEFAULT_DB,
                    help=f"corpus DB filename; it must be the corpus the --discovery was "
                         f"derived from (default: {DEFAULT_DB})")
    ap.add_argument("--out", default=None, help="grammar.json output path (default beside --discovery)")
    add_slice_args(ap)
    args = ap.parse_args()
    pieces = json.load(open(args.discovery, encoding="utf-8"))
    if args.name is not None:
        pieces, conn = _subset_to_slice(pieces, slice_from_ns(args, name=args.name),
                                        os.path.join(args.corpus, args.db))
        print(f"slice {args.name}: {len(pieces)} discovery pieces")
    else:
        conn = open_ro(os.path.join(args.corpus, args.db))
        # Same join as extract_type_grammars (discovery.piece_id -> DB), same gate: without
        # --workset nothing has intersected the two, so absence must be named here.
        assert_pieces_present(conn, [int(p["piece_id"]) for p in pieces],
                              db_label=args.db, source=f"discovery {os.path.basename(args.discovery)}")
    g = grammar(pieces, conn)
    print(report(g))
    # Beside the discovery, ALWAYS under a distinct name. The old default was a
    # `replace("discovery_raw.json", "grammar.json")` on the path, which silently became a no-op
    # -- and so overwrote the input -- for any discovery not named exactly `discovery_raw.json`
    # (`detected_raw.json`, the name the DETECT pass writes, is precisely that case).
    out = args.out or os.path.join(os.path.dirname(os.path.abspath(args.discovery)),
                                   "grammar.json")
    json.dump(g, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"\ngrammar written: {out}")


if __name__ == "__main__":
    main()
