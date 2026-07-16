"""Driver (IO shell) for item-1 verb-recipe mining.

Reads the committed discovery + decorated `.txt` of a workset, runs the pure `verb_mine.mine`,
and writes the regenerable deliverable under `runs/<workset>/`: `verb_recipes.yaml` (the enriched
recipes) + `verb_recipes.evidence.json` (n, self-keep, confusion, coverage, subdivision). This is
an ANALYSIS deliverable -- it does NOT touch the live `data/grammars/.../base_recipes.yaml`.

  python -m analysis.device.mine_verb_recipes [--workset wtc_prelude]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from analysis.device import discovery_io, verb_mine, verb_recipes

_PKG = Path(__file__).resolve().parent.parent            # analysis/


def run(workset: str) -> tuple:
    pieces = discovery_io.load_discovery(workset)
    recipes, evidence = verb_mine.mine(pieces, discovery_io.load_decorated(workset))
    out = _PKG / "runs" / workset
    out.mkdir(parents=True, exist_ok=True)
    (out / "verb_recipes.yaml").write_text(verb_recipes.emit_yaml(recipes), encoding="utf-8")
    (out / "verb_recipes.evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=True), encoding="utf-8")
    return recipes, evidence, out


if __name__ == "__main__":                                   # CLI entry (L016: print only here)
    ap = argparse.ArgumentParser(description="Mine verb realization recipes (item 1).")
    ap.add_argument("--workset", default="wtc_prelude")
    ns = ap.parse_args()
    _recipes, _evidence, _out = run(ns.workset)
    _cov = _evidence["_global"]["coverage"]
    print(f"wrote {_out / 'verb_recipes.yaml'}")
    print(f"coverage {_cov['coverage_pct']}%  ({_cov['covered_cells']} covered / "
          f"{_cov['residue_cells']} residue cells)")
    for _verb in verb_mine.CORE:
        _n, _ev = _recipes[_verb]["n"], _evidence[_verb]
        print(f"  {_verb:14s} cells={_n['cells']:3d} pieces={_n['pieces']:2d} runs={_n['runs']:4d} "
              f"recall={_ev['self_keep_recall']} passes={_ev['passes']}")
