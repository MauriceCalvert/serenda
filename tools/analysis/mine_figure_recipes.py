"""Driver (IO shell) for item-1 figure-recipe mining.

Reads the committed discovery + decorated `.txt` of a workset, runs the pure `figure_mine.mine`,
and writes the regenerable deliverable under `runs/<workset>/`: `figure_recipes.yaml` (the enriched
recipes) + `figure_recipes.evidence.json` (n, self-keep, confusion, coverage, subdivision). This is
an ANALYSIS deliverable -- it does NOT touch the live `data/grammars/.../base_recipes.yaml`.

  python tools/analysis/mine_figure_recipes.py [--workset wtc_prelude]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import analysis
from analysis.device import discovery_io, figure_mine, figure_recipes

_PKG = Path(analysis.__file__).resolve().parent   # the installed analysis/ package


def run(workset: str) -> tuple:
    pieces = discovery_io.load_discovery(workset)
    recipes, evidence = figure_mine.mine(pieces, discovery_io.load_decorated(workset))
    out = _PKG / "runs" / workset
    out.mkdir(parents=True, exist_ok=True)
    (out / "figure_recipes.yaml").write_text(figure_recipes.emit_yaml(recipes), encoding="utf-8")
    (out / "figure_recipes.evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=True), encoding="utf-8")
    return recipes, evidence, out


if __name__ == "__main__":                                   # CLI entry (L016: print only here)
    ap = argparse.ArgumentParser(description="Mine figure realization recipes (item 1).")
    ap.add_argument("--workset", default="wtc_prelude")
    ns = ap.parse_args()
    _recipes, _evidence, _out = run(ns.workset)
    _cov = _evidence["_global"]["coverage"]
    print(f"wrote {_out / 'figure_recipes.yaml'}")
    print(f"coverage {_cov['coverage_pct']}%  ({_cov['covered_cells']} covered / "
          f"{_cov['residue_cells']} residue cells)")
    for _figure in figure_mine.CORE:
        _n, _ev = _recipes[_figure]["n"], _evidence[_figure]
        print(f"  {_figure:14s} cells={_n['cells']:3d} pieces={_n['pieces']:2d} runs={_n['runs']:4d} "
              f"recall={_ev['self_keep_recall']} passes={_ev['passes']}")
