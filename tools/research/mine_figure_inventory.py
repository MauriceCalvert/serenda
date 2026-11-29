"""Mine a slice's FIGURE INVENTORY: each movement's first figure, its second, and their difference.

    python tools/research/mine_figure_inventory.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/figure_inventory.yaml`. #0508's ruled corpus question, and the
instrument it named as missing (operator 2026-09-22): *does Bach's second figure in a prelude
differ from his first in RHYTHM, in NOTE COUNT, or only in CONTOUR?* Every other mined artefact
records ONE figure per source movement -- `cell_vocabulary.yaml` is one row per movement by
construction -- so the axis the ruling named had no measurement at all.

THE FIRST FIGURE IS THE COMMITTED CELL, PROVED RATHER THAN CLAIMED. The inventory ranks the same
bucket dict `extract_cell_vocab.mine_cells` takes its maximum of, by the same key, over rows read
by the same `slice_rows`. This run then re-emits the slice's `cell_vocabulary.yaml` from the very
rows it measured and asserts the text is IDENTICAL to the committed file, so an inventory whose
rank 1 had drifted from the vocabulary cannot be written.

Population: the slice's movements with a FIRST figure -- a rank-1 bar-shape stated in at least
`MIN_CELL_BARS` distinct bars, the admission the committed vocabulary already applies. A movement
with no first figure has no second figure to compare one to; the exclusions are counted by reason.

A010: argv is read out here through `analysis.io.tool_args`; both flags are REQUIRED (L021), and
the out path is DERIVED from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import json
import os
import sqlite3
import sys
from pathlib import Path

from analysis.device.extract_cell_vocab import MIN_CELL_BARS, emit, mine_cells, slice_rows
from analysis.device.figure_inventory import (AXES, INVENTORY_DEPTH, SECOND_FLOORS, axis_tally,
                                              compare, inventory, modal_note_value, signs_of)
from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.mined_slice import slice_movements
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag

_OUT_NAME: str = "figure_inventory.yaml"
_VOCABULARY: str = "cell_vocabulary.yaml"
_USAGE: str = "python tools/research/mine_figure_inventory.py --db <canonical.db> --slice <name>"


def _prove_rank_one_is_the_committed_cell(*, rows: dict, metas: dict, slice_name: str,
                                          stamp_json: str) -> str:
    """Re-emit the slice's cell vocabulary from THESE rows and refuse a drift from the file.

    The whole instrument rests on rank 1 being the cell the engine already draws. That is a
    structural claim about one bucket dict and one ordering key, and a claim is not a
    measurement, so it is checked against the committed artefact every run."""
    committed = Path(mined_dir(slice_name)) / _VOCABULARY
    assert committed.is_file(), (
        f"no committed {committed}; the slice must be mined (tools\\analyse.cmd, phase 12) "
        f"before its figure inventory can be checked against it")
    fresh: str = emit(slice_name, mine_cells(rows_by_movement=rows, meta_by_movement=metas),
                      stamp_json=stamp_json)
    assert fresh == committed.read_text(encoding="utf-8"), (
        f"re-mining {committed} from the rows this inventory measured does NOT reproduce the "
        f"committed file. The inventory's rank-1 figure and the vocabulary's cell would then "
        f"be two different readings of one slice. Re-run the analysis pipeline's phase 12 "
        f"against this corpus before trusting either.")
    return str(committed)


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice, rank every movement's figures, tally the axes at each floor."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    works = slice_movements(conn=conn, db=str(db), slice_name=slice_name)
    stamp = stamp_of(conn, os.path.basename(str(db)))
    rows, metas = slice_rows(conn, sorted(works))
    conn.close()
    records, excluded = inventory(rows_by_movement=rows, meta_by_movement=metas)
    checked: str = _prove_rank_one_is_the_committed_cell(
        rows=rows, metas=metas, slice_name=slice_name,
        stamp_json=json.dumps(to_json(stamp)))
    return {"stamp": stamp, "records": records, "excluded": excluded, "works": works,
            "slice_name": slice_name, "n_works": len(works), "checked_against": checked,
            "tallies": {floor: axis_tally(records, floor=floor) for floor in SECOND_FLOORS}}


def _figure_row(figure) -> str:
    """One ranked figure as a flow mapping: what it is, how much of the movement it is."""
    return render_flow({
        "rank": figure.rank, "bars": figure.bars, "notes": len(figure.durations),
        "modal": modal_note_value(figure), "intervals": list(figure.intervals),
        "durations": list(figure.durations), "contour": list(signs_of(figure))})


def _movement_block(record, work: str) -> list[str]:
    """One `per_movement` entry: what the movement is, its figures, and the comparison."""
    lines = [f"  - work: {render_flow(work)}"]
    lines += render_mapping(
        {"movement": record.movement, "ordinal": record.ordinal, "mode": record.mode,
         "metre": record.metre, "movement_bars": record.total_bars,
         "distinct_bar_shapes": record.shapes}, indent=4)
    lines += ["    figures:"] + [f"      - {_figure_row(f)}" for f in record.figures]
    if len(record.figures) < 2:
        return lines + ["    second_vs_first: null"]
    return lines + [f"    second_vs_first: "
                    f"{render_flow(compare(record.figures[0], record.figures[1]))}"]


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "Each movement's ranked bar-figures and how its SECOND differs from its FIRST,",
            "on the three axes #0508's 2026-09-22 ruling names: RHYTHM (the duration",
            "sequence), NOTE COUNT, CONTOUR (the interval signs). A figure is a (contour,",
            "rhythm) bucket of the movement's bars, ranked by how many DISTINCT bars state",
            "it; rank 1 is the cell cell_vocabulary.yaml already carries, re-emitted and",
            "checked byte for byte each run. Read: src/analysis/device/figure_inventory.py.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "movements_in_slice": result["n_works"],
                    "with_a_first_figure": len(result["records"]),
                    "first_figure_bar_floor": MIN_CELL_BARS,
                    "inventory_depth": INVENTORY_DEPTH,
                    "voice": "soprano (highest-mean-pitch actuator) only",
                    "checked_against": os.path.basename(result["checked_against"])},
        caveats=[
            "The THREE AXES ARE NESTED, not independent. Two bar-shapes that agree on both "
            "contour and rhythm are ONE bucket, so every pair here differs on at least one: "
            "the joint distribution is three cells (contour_only, rhythm_only, both_axes), "
            "never four. And note_count_differs is a SUB-COUNT of rhythm_differs, because "
            "duration sequences of different lengths are different sequences.",
            "SECOND means second most STATED, counted in distinct bars. It is not a "
            "contiguity claim: nothing here asserts the second figure occupies a block of "
            "its own rather than alternating bar by bar with the first.",
            "rhythm_is_a_tiling marks the pair whose longer duration sequence is the "
            "shorter one stated k >= 2 times over -- the same rhythm at a different "
            "statement PERIOD, which must be read out of rhythm_differs, not with it.",
            "modal_note_value_differs is an UPPER BOUND on a governing-currency change: "
            "cell_currency bins the modal value by magnitude, so two different modal values "
            "can still share a currency bin.",
            "SOPRANO ONLY (operator ruling 2026-08-16): a figure-cell vocabulary is the "
            "figure voice's cell. A second figure Bach gives to the left hand alone is "
            "outside this measurement by construction.",
        ])
    lines += ["excluded:"] + render_mapping(dict(sorted(result["excluded"].items())), indent=2)
    lines += ["axes_by_second_figure_bar_floor:"]
    for floor, tally in result["tallies"].items():
        lines += [f"  {floor}: {render_flow(tally)}"]
    lines += ["per_movement:"]
    for record in result["records"]:
        lines += _movement_block(record, result["works"][record.movement])
    return "\n".join(lines) + "\n"


def report(*, result: dict) -> list[str]:
    """The pooled answer, stated n/n at every floor, for a reader at the terminal."""
    lines = [f"{result['slice_name']}: {result['n_works']} movements, "
             f"{len(result['records'])} with a first figure "
             f"(floor {MIN_CELL_BARS} bars); rank 1 checked against "
             f"{os.path.basename(result['checked_against'])}",
             f"  excluded: {render_flow(dict(sorted(result['excluded'].items())))}"]
    for floor, tally in result["tallies"].items():
        lines += [f"  SECOND figure stated in >= {floor} bars: n = {tally['n']}"]
        lines += [f"      {axis:32s} {tally[axis]:3}/{tally['n']:<3} "
                  f"{(tally[axis] / tally['n'] if tally['n'] else 0):.3f}" for axis in AXES]
    return lines


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name: str = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    out = os.path.join(mined_dir(slice_name), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    for line in report(result=result):
        print(line)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
