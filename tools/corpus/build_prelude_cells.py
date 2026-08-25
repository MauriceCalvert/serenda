"""Rebuild the prelude figure pool -- data/grammars/device_schedule/motion_preludes_cells.yaml --
from the WHOLE canonical.db.

A prelude's identity is its running figure. Drawing that figure from only the ~20 motion-prelude
movements (the old narrow genre slice) gave FOUR cells, so two seeds routinely sounded identical; the
corpus-wide source (operator ruling 2026-08-19) widened it. This mines every canonical movement's
invariant cell (`analysis.device.extract_cell_vocab`, admitted only where its source stated it in
>= 8 bars) and keeps the subset that is a PRELUDE FIGURE (`is_prelude_suitable`), deduped by figure.

The suitability gate is now CURRENCY-AGNOSTIC and corpus-grounded (finding 0330, operator ruling
2026-08-25): its old floors were calibrated to four perpetual-16th exemplars and rejected a third of
real Bach prelude figures -- the 8th-governed ones -- manufacturing a 16th monoculture. The light
floors (pervades + does not stall + on the 1/16 compose grid) keep the real 8th/16th currency spread,
so a device-schedule prelude can draw a governing currency per seed. The corpus-wide source is
retained deliberately: the prelude genre slice alone yields only 8 figures under the current
soprano-only mine (too thin for cross-seed variety), whereas any invariant tiling figure that
pervades and does not stall is usable prelude material regardless of its source genre -- the
2026-08-19 rationale, unchanged. Deterministic (no RNG): rerun verbatim after a canonical rebuild.

`corpus/` is main-checkout-only (gitignored), so from an external worktree point `--db` at the main
checkout's DB; the output YAML is written into whichever checkout you run from.

    PYTHONPATH=src .venv\\Scripts\\python.exe tools\\corpus\\build_prelude_cells.py \\
        --db <main-checkout>\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sqlite3
from pathlib import Path

from analysis.device.extract_cell_vocab import CellVocab, MinedCell, emit, mine_slice_cells
from analysis.device.prelude_suitability import is_prelude_suitable
from analysis.io.corpus_provenance import stamp_of, to_json

logger: logging.Logger = logging.getLogger("build_prelude_cells")

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parents[1]                       # tools/corpus -> tools -> repo root
_DEFAULT_DB = _REPO / "corpus" / "canonical.db"
_DEFAULT_OUT = _REPO / "data" / "grammars" / "device_schedule" / "motion_preludes_cells.yaml"
# The consuming genre's file identity (device_schedule_cells reads `<schedule_type>_cells.yaml`).
_SLICE_NAME = "motion_preludes"


def _dedup(cells: list[MinedCell]) -> "tuple[list[MinedCell], int]":
    """One cell per distinct FIGURE (intervals + durations). Keep the highest-coverage
    representative, so the provenance names the movement that most tiled that figure (846 over
    846a). Returns the kept cells (coverage desc, then catalogue) and the count merged away."""
    best: dict[tuple, MinedCell] = {}
    merged: int = 0
    for c in cells:
        key = (c.intervals, c.durations)
        if key not in best:
            best[key] = c
            continue
        merged += 1
        if c.coverage > best[key].coverage:
            best[key] = c
    kept = sorted(best.values(),
                  key=lambda c: (-c.coverage, c.catalog_number, c.ordinal))
    return kept, merged


def build(db_path: Path, out_path: Path) -> dict:
    """Mine every canonical movement, keep the prelude-suitable figures, dedup, emit."""
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    movements = [row[0] for row in conn.execute("SELECT ID FROM vMovement ORDER BY ID")]
    vocab = mine_slice_cells(conn, movements)
    suitable = [c for c in vocab.cells if is_prelude_suitable(c)]
    unsuitable = len(vocab.cells) - len(suitable)
    kept, merged = _dedup(suitable)
    excluded = dict(vocab.excluded)
    excluded["not a prelude figure (slow / sparse / not pervasive)"] = unsuitable
    excluded["duplicate figure (same intervals + durations)"] = merged
    pool = CellVocab(cells=tuple(kept), excluded=excluded)
    stamp = json.dumps(to_json(stamp_of(conn, os.path.basename(str(db_path)))))
    out_path.write_text(emit(_SLICE_NAME, pool, stamp_json=stamp), encoding="utf-8")
    return {"movements": len(movements), "invariant_cells": len(vocab.cells),
            "suitable": len(suitable), "pool": len(kept), "merged": merged}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Rebuild the prelude figure pool from the whole canonical.db.")
    parser.add_argument("--db", type=Path, default=_DEFAULT_DB,
                        help="canonical.db (main-checkout-only; point here from a worktree)")
    parser.add_argument("--out", type=Path, default=_DEFAULT_OUT, help="output cells YAML")
    args = parser.parse_args()
    assert args.db.exists(), (
        f"no DB at {args.db}. corpus/ is main-checkout-only (gitignored); from a worktree pass "
        f"--db pointing at the main checkout's corpus/canonical.db.")
    stats = build(args.db, args.out)
    logger.info(
        "prelude figure pool: %d movements -> %d invariant cells -> %d prelude-suitable -> "
        "%d in pool (%d duplicate figures merged). wrote %s",
        stats["movements"], stats["invariant_cells"], stats["suitable"],
        stats["pool"], stats["merged"], args.out)


if __name__ == "__main__":
    main()
