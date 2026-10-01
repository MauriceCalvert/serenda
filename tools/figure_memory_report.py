# lawcheck: M008 analysis/reporting CLI -- one worker per piece reading the columns in order, then the report writers
"""figure_memory_report -- THE FIGURE-MEMORY REPORTER (docs/Tier3_Design/figure_memory.md S7.2, S7.4, S7.6, S8.3,
S8.4 steps 5-6; A.0 R20, R27, R28, R29): the stage's measuring tool over any composed surface -- every column, measured
on one batch folder of composes (`output/nvoice_parts/m1/runtime/baseline_batch.py`'s layout, one sub-folder per
compose), per piece and pooled, and a compare of two such reports. M1h and M1p run it on their own before and after
surfaces (S7.6).

    .venv\\Scripts\\python.exe tools\\figure_memory_report.py measure <batch folder> --workers 8 [--out DIR]
    .venv\\Scripts\\python.exe tools\\figure_memory_report.py compare <before> <after> --out DIR

MEASURE runs one process per compose, on the tree that runs it: each piece's plan is rebuilt by the plan mirror and
proved the compose's own first (`figure_memory_report_plan`), so a folder composed by another tree is a stop. Its
columns:
  1 d013          parallel perfects beginning in a spun span, spun->close included (`figure_memory_report_vertical`)
  2 openings      runner / barline / later-statement openings on an altered fifth (`figure_memory_report_open`)
  3 openings      barline perfects (the same module)
  4 root          the downbeat-root rate (`probe_bar_repeats` statistic 3, `figure_memory_report_surface`)
  5 weak          held-and-unresolved weak attacks, M1.0 F4's own module on our `.note` (the same module)
  6 replays       literal replay pairs, both voices, arches included (`probe_bar_repeats` statistic 1)
  7 metric        the metric_parallels class, per piece and at S8.3's named sites (`figure_memory_report_vertical`)
  8 runner        opening members, barline move <= 2 / >= 8 st, within-bar monotone opening runs
                  (`figure_memory_report_runner`, read off the line-plan door)
  9 handover      hand-over approaches more than an octave from the planned entry (`figure_memory_report_marks`)
  10 echo         hand-offs and their echo marks (the same module)
  11 pedal_seams  seams by class and the members at pedal-entered seams (`figure_memory_report_vertical`)
  12 line         L's departures, cures and residuals (`figure_memory_report_marks`)
plus E010 (S8.4 step 5): each piece's error count from its trace. A refused compose is a row with its own message.
It writes `figure_memory_report.yaml` and `.md` into --out (default: the batch folder itself), and never writes M1.0's
data: an "ours" number stays the reporter's (R29).

COMPARE reads two MEASURE reports (each a report YAML, or the folder its measure wrote into) and writes
`figure_memory_compare.yaml` and `.md`: per piece, every numeric column that moved, as [before, after, delta] (no
delta where one side lacks the column), and the pooled row's.
"""
from __future__ import annotations

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

from figure_memory_report_marks import echo, handover, line
from figure_memory_report_open import openings
from figure_memory_report_out import compare, markdown, pooled
from figure_memory_report_plan import plan_context
from figure_memory_report_read import read_composed, refusal_of
from figure_memory_report_runner import door_columns, runner_context
from figure_memory_report_surface import probe_columns, weak_attacks
from figure_memory_report_vertical import d013, metric, pedal_seams

REPORT, COMPARE = "figure_memory_report", "figure_memory_compare"
# One BLAS thread per worker, as the compose batch runs them: each worker's BLAS otherwise starts a pool per core,
# and 32 workers of such pools exhausted memory (OpenBLAS allocation failure, M1.1 layers b/c).
BLAS_CAPS: dict[str, str] = {k: "1" for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                                               "NUMEXPR_NUM_THREADS")}


def measure_piece(job: str) -> tuple[str, dict[str, object]]:
    """One compose's row, keyed by its piece stem (a refused one by its folder)."""
    folder = Path(job)
    if not any(folder.glob("*.note")):
        return folder.name, {"status": "refused", "folder": folder.name, "refusal": refusal_of(folder)}
    c = read_composed(folder)
    ctx = plan_context(c)
    rc = runner_context(ctx)
    row: dict[str, object] = {
        "status": "composed", "folder": c.folder, "bars": c.probe.bars, "errors": c.probe.errors,
        "warnings": c.probe.warnings, "d013": d013(c, ctx), "openings": openings(c, rc), **probe_columns(c),
        "weak": weak_attacks(c), "metric": metric(c), "runner": door_columns(ctx, rc),
        "pedal_seams": pedal_seams(c, ctx), "handover": handover(ctx), "echo": echo(ctx), "line": line(ctx)}
    return c.stem, row


def measure(folder: Path, *, workers: int, out: Path) -> None:
    subs = sorted(p for p in folder.iterdir() if p.is_dir())
    assert subs, f"{folder} holds no compose sub-folder -- point measure at a baseline_batch.py --out folder"
    os.environ.update(BLAS_CAPS)   # before the pool: every worker inherits its environment at spawn
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pieces = dict(pool.map(measure_piece, [str(p) for p in subs]))
    assert len(pieces) == len(subs), f"{folder}: two sub-folders composed one piece stem; a batch composes each once"
    report = {"folder": str(folder), "pieces": pieces, "pooled": pooled(pieces)}
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{REPORT}.yaml").write_text(yaml.safe_dump(report, sort_keys=False, width=200), encoding="utf-8")
    text = markdown(title=f"Figure memory report: {folder.name}", pieces=pieces, pool=report["pooled"])
    (out / f"{REPORT}.md").write_text(text, encoding="utf-8")
    print(text)


def compare_markdown(result: dict[str, object]) -> str:
    lines = [f"# Figure memory compare: {result['before']} -> {result['after']}", "",
             f"only before: {result['only_before']}; only after: {result['only_after']}", "",
             "| piece | column | before | after | delta |", "|---|---|---|---|---|"]
    for name, cols in result["pieces"].items():
        lines.extend(f"| {name} | {k} | {v[0]} | {v[1]} | {v[2]} |" for k, v in cols.items())
    lines.extend(f"| POOLED | {k} | {v[0]} | {v[1]} | {v[2]} |" for k, v in result["pooled"].items())
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("measure", help="measure one batch folder")
    m.add_argument("folder", type=Path)
    m.add_argument("--workers", type=int, required=True, help="processes, one compose each (at most 32)")
    m.add_argument("--out", type=Path, help="where the report goes (absent: the batch folder itself)")
    c = sub.add_parser("compare", help="compare two measure reports (a report YAML or its folder each)")
    c.add_argument("before", type=Path)
    c.add_argument("after", type=Path)
    c.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.mode == "measure":
        assert args.folder.is_dir() and 1 <= args.workers <= 32, "measure needs a batch folder and 1..32 workers"
        measure(args.folder, workers=args.workers, out=args.out or args.folder)
        return 0
    reports = [p / f"{REPORT}.yaml" if p.is_dir() else p for p in (args.before, args.after)]
    assert all(p.is_file() for p in reports), f"compare reads two measure reports (or their folders): {reports}"
    result = compare(*(yaml.safe_load(p.read_text(encoding="utf-8")) for p in reports))
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"{COMPARE}.yaml").write_text(yaml.safe_dump(result, sort_keys=False, width=200), encoding="utf-8")
    text = compare_markdown(result)
    (args.out / f"{COMPARE}.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
