"""CLI entry for ``analysis.device.extract_type_grammars`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/device/extract_type_grammars.py; the callables it drives
stay there and are imported below. Body unchanged by the move.

It is also the SEAM between the two legs. The span mine (`extract_span_bars`) needs the
composer's authored fallback spans and its reserved opening head to solve the ground device's
residual, and nothing under src/analysis imports src/device_schedule or src/composition_model.
This tool sits above both, so it reads each from its own authority here and hands them down.
"""

from __future__ import annotations
import argparse
from pathlib import Path
from analysis.io.selection import DEFAULT_DB, default_corpus

from analysis.device.extract_type_grammars import _REPO, build_grammar
from composition_model.device_schedule_geometry import INTRO_BARS
from device_schedule.grammar_recipes import load_recipes


def main() -> list[str]:
    ap = argparse.ArgumentParser(description="Per-type device-schedule grammars from a discovery.")
    # REQUIRED, with no default: the old default named the deleted
    # analysis/discovery/bach_prelude/ tree, so running this bare would have mined a path that
    # cannot exist -- and this tool OVERWRITES the live device-schedule grammars.
    ap.add_argument("--discovery", type=Path, required=True,
                    help="discovery-schema JSON (per-piece figures/devices/rules). "
                         "tools/analysis/analyse.py writes one as "
                         "data/mined/<label>/detected_raw.json")
    ap.add_argument("--corpus", default=default_corpus(),
                    help="corpus dir with the (gitignored) DBs; from a worktree point at "
                         "the main checkout's corpus/")
    ap.add_argument("--db", default=DEFAULT_DB,
                    help=f"corpus DB filename (default: {DEFAULT_DB}); must be the corpus the "
                         f"--discovery was derived from, and is checked piece-by-piece")
    ap.add_argument("--out-dir", type=Path, required=True,
                    help="grammar output dir -- REQUIRED. There is no default: the old one "
                         "named data/grammars/device_schedule/, the grammars composition "
                         "executes at runtime, so forgetting the flag overwrote the composer.")
    ap.add_argument("--name", required=True,
                    help="the SLICE this discovery came from -- the grammar is named for it")
    ns = ap.parse_args()
    recipes = load_recipes()
    return build_grammar(discovery=ns.discovery, corpus_dir=ns.corpus, db=ns.db,
                         out_dir=ns.out_dir, slice_name=ns.name,
                         base_spans={n: d.span_bars for n, d in recipes.devices.items()},
                         reserved_bars=INTRO_BARS)


if __name__ == "__main__":
    for _line in main():
        print(_line)
