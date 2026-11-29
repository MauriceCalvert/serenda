"""Mine a slice's SEQUENCE RUNS, above and below the DETECT pass's three-bar floor.

    python tools/research/mine_sequence_spans.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/sequence_spans.yaml`: per work and pooled, the run-length
distribution and the per-direction STEP histogram at `min_bars=2` and at `min_bars=3`. The
campaign's item 5 asks how long Bach's shortest sequences are, and the detector cannot
answer it: its floor is three bars, so a two-bar sequence is invisible to it. This reads
the same decorated set with the floor lowered, and reports both so the floor's cost is the
difference between two columns rather than an assertion.

The search is `analysis.device.detect_seq_runs.sequence_runs` -- the DETECT pass's own walk,
parameterised; the bars walked are `detect_devices.body_bars`, the pass's own body.

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). Both `--db` and `--slice` are REQUIRED (L021). The out path is DERIVED
from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import os
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from analysis.device.detect_devices import body_bars
from analysis.device.detect_seq import SEQ_MIN_BARS
from analysis.device.detect_seq_runs import sequence_runs
from analysis.device.discovery_io import load_decorated
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_rows
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag

_OUT_NAME: str = "sequence_spans.yaml"
_USAGE: str = "python tools/research/mine_sequence_spans.py --db <canonical.db> --slice <name>"
_DIRECTIONS: tuple[str, ...] = ("D.sequence.down", "D.sequence.up")
# The two floors reported side by side: the measurement's and the DETECT pass's own.
_BELOW_FLOOR: int = 2


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the slice's decorated set and walk it at both floors."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    conn.close()
    decorated = load_decorated(Path(mined_dir(slice_name)) / "decorated")
    per_work: dict[str, dict[int, dict[str, list[tuple[int, int, int]]]]] = {}
    for work in sorted(by_work, key=work_sort_key):
        piece = decorated[by_work[work]]
        body = body_bars(piece)
        per_work[work] = {floor: sequence_runs(piece, body, min_bars=floor)
                          for floor in (_BELOW_FLOOR, SEQ_MIN_BARS)}
    return {"stamp": stamp, "per_work": per_work, "slice_name": slice_name,
            "n_works": len(by_work)}


def _pooled(per_work: dict, floor: int, direction: str) -> dict:
    lengths: Counter = Counter()
    steps: Counter = Counter()
    for runs in per_work.values():
        for _first, length, step in runs[floor][direction]:
            lengths[length] += 1
            steps[step] += 1
    return {"runs": sum(lengths.values()),
            "lengths": {n: lengths[n] for n in sorted(lengths)},
            "steps": {n: steps[n] for n in sorted(steps)}}


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "Sequence runs per movement at two floors: `runs_2` counts two-bar runs the",
            "DETECT pass cannot see, `runs_3` reproduces what it does see. A row is",
            "[first_bar, length_in_bars, folded_diatonic_step]; a negative step descends.",
            "Search: src/analysis/device/detect_seq_runs.py (the pass's own walk).",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "floors": [_BELOW_FLOOR, SEQ_MIN_BARS]},
        caveats=[
            "A run is constant-root-motion over ADJACENT bars read off the decorated harm "
            "labels; a sequence Bach writes over a changing step, or across a bar the "
            "decorator could not label, is not counted. These are lower bounds.",
            "`runs_3` is a subset of `runs_2` only in extent, not in count: lowering the "
            "floor can also JOIN what the higher floor split, so compare spans, not totals.",
            "A two-bar run is ONE repetition of a root step -- a progression that may or may "
            "not be heard as a sequence. Three bars is where the pattern is stated and "
            "repeated. Read `runs_2` as the ceiling on how many short sequences there could "
            "be, never as a count of sequences Bach wrote.",
        ])
    lines += ["pooled:"]
    for floor in (_BELOW_FLOOR, SEQ_MIN_BARS):
        lines += [f"  min_bars_{floor}:"]
        for direction in _DIRECTIONS:
            lines += [f"    {direction}: {render_flow(_pooled(per_work, floor, direction))}"]
    lines += ["per_work:"]
    for work in per_work:
        lines += [f"  {work}:"]
        for floor in (_BELOW_FLOOR, SEQ_MIN_BARS):
            rows = [list(run) for direction in _DIRECTIONS
                    for run in sorted(per_work[work][floor][direction])]
            lines += [f"    runs_{floor}:" + (" []" if not rows else "")]
            lines += render_rows(rows, indent=6)
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    out = os.path.join(mined_dir(slice_name), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    print(f"{out}: {len(result['per_work'])} works")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
