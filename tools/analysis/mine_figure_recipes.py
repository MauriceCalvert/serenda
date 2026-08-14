"""Driver (IO shell) for item-1 figure-recipe mining.

Reads a discovery JSON + its decorated `.txt` set, runs the pure `figure_mine.mine`, and writes
the regenerable deliverable under `data/mined/<name>/`: `figure_recipes.yaml` (the recipes) +
`figure_recipes.evidence.json` (n, the note-level confusion table, coverage, subdivision). This is
an ANALYSIS deliverable -- it does NOT touch the live `data/grammars/.../base_recipes.yaml`.

Both inputs are REQUIRED. They used to be resolved from a `--workset` name against the committed
`analysis/discovery/<workset>/` tree, which was deleted with the corpus rebuild (bach.db piece
ids), so a name-shaped default could only ever name a path that does not exist (L021).

  python tools/analysis/mine_figure_recipes.py --discovery <discovery.json> --decorated <dir>
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from analysis.io.paths import mined_dir

from analysis.device import discovery_io, figure_mine, figure_recipes



def run(discovery: Path, decorated: Path, name: str) -> tuple:
    pieces = discovery_io.load_discovery(discovery)
    recipes, evidence = figure_mine.mine(pieces, discovery_io.load_decorated(decorated))
    out = Path(mined_dir(name))
    out.mkdir(parents=True, exist_ok=True)
    (out / "figure_recipes.yaml").write_text(figure_recipes.emit_yaml(recipes), encoding="utf-8")
    (out / "figure_recipes.evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=True), encoding="utf-8")
    return recipes, evidence, out


if __name__ == "__main__":                                   # CLI entry (L016: print only here)
    ap = argparse.ArgumentParser(description="Mine figure realization recipes (item 1).")
    ap.add_argument("--discovery", type=Path, required=True,
                    help="discovery-schema JSON; tools/analysis/analyse.py writes one as "
                         "data/mined/<label>/detected_raw.json")
    ap.add_argument("--decorated", type=Path, required=True,
                    help="directory of decorated .txt pieces the discovery labelled")
    ap.add_argument("--name", default="figure_recipes",
                    help="slice name; output goes to data/mined/<name>/")
    ns = ap.parse_args()
    _recipes, _evidence, _out = run(ns.discovery, ns.decorated, ns.name)
    _cov = _evidence["_global"]["coverage"]
    print(f"wrote {_out / 'figure_recipes.yaml'}")
    print(f"coverage {_cov['coverage_pct']}%  ({_cov['covered_cells']} covered / "
          f"{_cov['residue_cells']} residue cells)")
    for _figure in figure_mine.CORE:
        _n, _ev = _recipes[_figure]["n"], _evidence[_figure]
        _self = _ev["confusion"].get(_figure, 0)             # the figure's own share of its cells' notes
        print(f"  {_figure:14s} cells={_n['cells']:3d} pieces={_n['pieces']:2d} runs={_n['runs']:4d} "
              f"self%={_self}")
