"""Rebuild the prelude figure pool -- data/grammars/device_schedule/motion_preludes_cells.yaml --
by PROMOTING a staged prelude slice's mined cell vocabulary through the prelude-figure gates.

A prelude's identity is its running figure, and the figure must be a PRELUDE's. The pool was mined
corpus-wide from 2026-08-19 (a four-cell narrow slice had made seeds sound identical; the operator
ruled every pervasive tiling figure usable prelude material) -- and on five auditioned seeds that
pool drew a pedal exercise, a gigue, a fantasia, a trio-sonata movement and a concerto transcription,
none of its ten prelude figures, for pieces the operator heard as "cut from the same cloth"
(docs/Tier3_Design/prelude_break_plan.md S2 P1, S5.3 A1, 2026-09-15). The ruling is overturned on
that evidence. The population is now the staged `preludes` slice's OWN cell vocabulary --
`data/mined/preludes/cell_vocabulary.yaml`, the analysis pipeline's phase-12 deliverable over the
96 preludes (46 rows, every source a prelude: WTC I/II, the English Suites, the little preludes,
BWV 999, 1006), corpus-stamped -- promoted here, which `data/mined/_readme.md` names as the
separate, deliberate act it is. It is NOT re-mined through `mine_slice_cells`: that reader admits a
soprano-only cell and yields 21 rows / 8 figures on the same slice, the "too thin" pool the
2026-08-19 ruling reacted to. The corpus-wide pool is kept beside the new one as
`corpus_wide_cells.yaml` for any genre that wants any tiling figure regardless of source; no genre
reads it today.

The suitability gate is CURRENCY-AGNOSTIC and corpus-grounded (finding 0330, operator ruling
2026-08-25): light floors (pervades + does not stall + on the 1/16 compose grid) keep the real
8th/16th currency spread, so a device-schedule prelude can draw a governing currency per seed.
Deterministic (no RNG, no DB): rerun verbatim after the slice is re-mined.

    .venv\\Scripts\\python.exe tools\\corpus\\build_prelude_cells.py --slice preludes
"""
from __future__ import annotations

import argparse
import json
import logging
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.device.extract_cell_vocab import CellVocab, MinedCell, emit
from analysis.device.prelude_suitability import is_prelude_suitable
from analysis.io.mined_slice import provenance_path
from analysis.io.paths import mined_dir

logger: logging.Logger = logging.getLogger("build_prelude_cells")

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parents[1]                       # tools/corpus -> tools -> repo root
_DEFAULT_OUT = _REPO / "data" / "grammars" / "device_schedule" / "motion_preludes_cells.yaml"
# The consuming genre's file identity (device_schedule_cells reads `<schedule_type>_cells.yaml`).
_SLICE_NAME = "motion_preludes"
_VOCAB_NAME = "cell_vocabulary.yaml"
# The meta line that records WHICH staged slice the pool was promoted from, so a reader (and
# tests/prelude_cell_pool_test.py) can check every cell's provenance against that slice.
_POPULATION_KEY = "  population:"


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


def _row(raw: dict, *, source: Path) -> MinedCell:
    """One vocabulary row as a MinedCell; every field checked (external data)."""
    src, ev = raw.get("source"), raw.get("evidence")
    assert isinstance(src, dict) and isinstance(ev, dict), f"{source}: a cell lacks source/evidence"
    intervals = tuple(int(i) for i in raw["intervals"])
    durations = tuple(Fraction(str(d)) for d in raw["durations"])
    assert len(durations) == len(intervals) + 1, (
        f"{source}: cell {src} has {len(intervals)} intervals against {len(durations)} durations")
    return MinedCell(
        catalog_number=str(src["catalog_number"]), ordinal=int(src["ordinal"]),
        title=str(src.get("title", "")), mode=str(src["mode"]), metre=str(src["metre"]),
        intervals=intervals, durations=durations, bars=int(ev["bars"]),
        coverage=float(ev["coverage"]), anchor_degrees=dict(ev.get("anchor_degrees", {})))


def load_vocabulary(*, slice_name: str) -> tuple[CellVocab, str]:
    """The staged slice's mined vocabulary and its corpus stamp (JSON), the stamp checked against
    the slice's own provenance so a vocabulary from another mining run cannot be promoted."""
    path = Path(mined_dir(slice_name)) / _VOCAB_NAME
    assert path.is_file(), (
        f"no mined cell vocabulary at {path}; the slice must be mined first "
        f"(tools\\analyse.cmd, phase 12) before its figures can be promoted")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and isinstance(data.get("cells"), list) and data["cells"], (
        f"{path} must be a mapping with a non-empty `cells:` list")
    meta = data.get("meta")
    assert isinstance(meta, dict) and meta.get("slice") == slice_name and "corpus" in meta, (
        f"{path}: meta must name slice {slice_name!r} and carry its corpus stamp")
    with open(provenance_path(slice_name=slice_name), encoding="utf-8") as handle:
        staged = json.load(handle).get("corpus")
    assert staged == meta["corpus"], (
        f"{path} is stamped against a different corpus generation than the slice's provenance.json; "
        f"re-mine the slice -- artefacts are regenerated, never repointed")
    cells = tuple(_row(raw, source=path) for raw in data["cells"])
    excluded = meta.get("excluded", {})
    assert isinstance(excluded, dict), f"{path}: meta.excluded must be a mapping"
    return CellVocab(cells=cells, excluded=dict(excluded)), json.dumps(meta["corpus"])


def _with_population(text: str, *, slice_name: str, n_cells: int) -> str:
    """The emitted YAML with a `meta.population` line naming the staged slice and the vocabulary
    it was promoted from, inserted after `meta.slice`."""
    marker: str = f"  slice: {_SLICE_NAME}\n"
    assert text.count(marker) == 1, "emit() no longer writes the meta.slice line this hooks on"
    line: str = (f"{_POPULATION_KEY} {{slice: {slice_name}, source: {_VOCAB_NAME}, "
                 f"vocabulary_cells: {n_cells}}}\n")
    return text.replace(marker, marker + line)


def build(out_path: Path, *, slice_name: str) -> dict:
    """Promote the staged slice's vocabulary: keep the prelude-suitable figures, dedup, emit."""
    vocab, stamp = load_vocabulary(slice_name=slice_name)
    suitable = [c for c in vocab.cells if is_prelude_suitable(c)]
    unsuitable = len(vocab.cells) - len(suitable)
    kept, merged = _dedup(suitable)
    excluded = dict(vocab.excluded)
    excluded["not a prelude figure (slow / sparse / not pervasive)"] = unsuitable
    excluded["duplicate figure (same intervals + durations)"] = merged
    pool = CellVocab(cells=tuple(kept), excluded=excluded)
    text = _with_population(emit(_SLICE_NAME, pool, stamp_json=stamp),
                            slice_name=slice_name, n_cells=len(vocab.cells))
    out_path.write_text(text, encoding="utf-8")
    return {"vocabulary": len(vocab.cells), "suitable": len(suitable), "pool": len(kept),
            "merged": merged}


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Rebuild the prelude figure pool by promoting a staged slice's cell vocabulary.")
    parser.add_argument("--slice", required=True,
                        help="the staged slice (data/mined/<slice>/cell_vocabulary.yaml) to promote")
    parser.add_argument("--out", type=Path, default=_DEFAULT_OUT, help="output cells YAML")
    args = parser.parse_args()
    stats = build(args.out, slice_name=args.slice)
    logger.info(
        "prelude figure pool (slice %s): %d vocabulary cells -> %d prelude-suitable -> %d in pool "
        "(%d duplicate figures merged). wrote %s",
        args.slice, stats["vocabulary"], stats["suitable"], stats["pool"], stats["merged"], args.out)


if __name__ == "__main__":
    main()
