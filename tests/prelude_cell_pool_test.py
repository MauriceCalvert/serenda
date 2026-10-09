"""The prelude figure pool has PRELUDE provenance (prelude break plan A1, 2026-09-16).

`data/grammars/device_schedule/motion_preludes_cells.yaml` is promoted from the staged preludes
slice's own mined vocabulary; every cell in it must be a row of that vocabulary, carry the same
corpus stamp, pass the prelude-figure gate, and be a distinct figure. A pool that drifted back to a
corpus-wide mine, or to a stale vocabulary, fails here.
"""
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from analysis.device.extract_cell_vocab import MinedCell
from analysis.device.prelude_suitability import is_prelude_suitable

_ROOT = Path(__file__).resolve().parent.parent
_POOL = _ROOT / "data" / "grammars" / "device_schedule" / "motion_preludes_cells.yaml"


def _load(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict) and data.get("cells"), f"{path}: no cells"
    return data


def _figure(raw: dict) -> tuple[tuple[int, ...], tuple[Fraction, ...]]:
    return (tuple(int(i) for i in raw["intervals"]),
            tuple(Fraction(str(d)) for d in raw["durations"]))


def _mined(raw: dict) -> MinedCell:
    src, ev = raw["source"], raw["evidence"]
    intervals, durations = _figure(raw)
    return MinedCell(catalog_number=str(src["catalog_number"]), ordinal=int(src["ordinal"]),
                     title=str(src.get("title", "")), mode=str(src["mode"]), metre=str(src["metre"]),
                     intervals=intervals, durations=durations, bars=int(ev["bars"]),
                     coverage=float(ev["coverage"]), anchor_degrees=dict(ev.get("anchor_degrees", {})))


# KNOWN, measured, and his to resolve (data/mined/_readme.md, the 2026-10-09 re-mine, "Found, not this programme's"):
# the live pool (2026-09-16) was promoted from a vocabulary whose soprano read harvested ACCOMPANIMENT figures (BWV 829's
# left-hand broken octaves), and the rebuilt corpus's honest soprano-only vocabulary re-promotes to 8 cells -- the thin
# pool he refused (2026-08-19). Strict: the moment the pool is re-promoted from its vocabulary, this passes and the
# marker must go.
@pytest.mark.xfail(strict=True, reason="the live prelude cell pool predates the rebuilt corpus's soprano-only vocabulary; "
                   "re-promotion (8 cells) awaits his ruling -- data/mined/_readme.md, the 2026-10-09 re-mine")
def check_every_pool_cell_is_a_row_of_the_staged_slice_vocabulary() -> None:
    pool = _load(_POOL)
    population = pool["meta"].get("population")
    assert isinstance(population, dict) and population.get("slice"), (
        "the pool must name the staged slice it was promoted from (meta.population)")
    vocab_path = _ROOT / "data" / "mined" / str(population["slice"]) / str(population["source"])
    vocab = _load(vocab_path)
    assert vocab["meta"]["corpus"] == yaml.safe_load(str(pool["meta"]["corpus"])) or \
        vocab["meta"]["corpus"] == pool["meta"]["corpus"], "the pool and its vocabulary must share a corpus stamp"
    rows = {(_figure(r), str(r["source"]["catalog_number"]), int(r["source"]["ordinal"])) for r in vocab["cells"]}
    for raw in pool["cells"]:
        key = (_figure(raw), str(raw["source"]["catalog_number"]), int(raw["source"]["ordinal"]))
        assert key in rows, f"pool cell {raw['source']} is not a row of {vocab_path.name}"


def check_every_pool_cell_passes_the_prelude_gate_and_figures_are_distinct() -> None:
    pool = _load(_POOL)
    figures = [_figure(r) for r in pool["cells"]]
    assert len(figures) == len(set(figures)), "duplicate figures in the pool"
    assert all(is_prelude_suitable(_mined(r)) for r in pool["cells"])


def check_the_pool_is_wide_enough_for_cross_seed_variety() -> None:
    """The 2026-08-19 ruling's complaint against a narrow slice was FOUR cells; the promoted
    preludes vocabulary carries an order of magnitude more, in both grid currencies."""
    pool = _load(_POOL)
    assert len(pool["cells"]) >= 30, f"only {len(pool['cells'])} cells: the promotion lost the vocabulary"
