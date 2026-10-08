r"""Validate the committed BWV 1001-1012 sources by re-running the Stage 0 audit against them.

    .venv\Scripts\python.exe tools\corpus\solo_strings_commit_check.py --db <canonical.db>
        --comparator <Bach Violin Dataset scores root> [--dcml <DCML bach_solo root>] [--out report.json]

violin_prelude.md S5. For every row of `corpus/sources/bach/_manifest.yaml`:

1. the committed file on disk has the manifest's sha256 and re-reads as one stream;
2. the manifest's fold map UNFOLDS it to the played source -- the source named by the commit table,
   re-read and sha-checked, with the table's repairs applied and its streams merged -- note for note;
3. every note the committed text changes against the merged ORIGINAL lies at a tick a repair names;
4. the audit (`solo_strings_audit.audit_source`) is run on the unfolded line, on the committed
   file's own bar grid (`solo_strings_file_facts`, the override the audit's real-data tests share),
   against the comparator edition (violin): the bars it still disagrees on must
   be exactly the manifest's `expected_disagreements` -- the MIDI readings the NBA backs -- plus bars
   the audit excuses as ornaments and bars whose only difference is a unison twin the merge sounded
   once. An unexpected disagreement, or an expected one that no longer disagrees, is a failure.
5. the CELLO (`--dcml`; dcml_programme.md S5, ruling R2: the DCML score is its comparator, a witness):
   the committed file -- FOLDED, so the notated text -- against DCML's in notated order
   (`solo_strings_audit_dcml`: DCML's repeat marks are too unreliable to expand by), bar by bar on the
   committed file's own grid, under the same rule as 4; a cello row's `expected_disagreements` are
   therefore COMMITTED bars, the readings the commit table keeps against DCML.

Read-only: the DB is opened read-only, nothing is written but --out. Exit 1 when anything fails.
"""
from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path

import yaml

import solo_strings_audit as audit_tool
from solo_strings_audit_corpus import Triple, corpus_facts, open_corpus
from solo_strings_audit_compare import comparator_report
from solo_strings_audit_midi import BarGrid, SourceNote, locate, read_midi
from solo_strings_audit_names import at_text
from solo_strings_audit_dcml import dcml_name, read_dcml_comparator
from solo_strings_audit_score import read_comparator
from solo_strings_commit_fold import unfold
from solo_strings_commit_merge import merge_streams
from solo_strings_commit_movement import played_source
from solo_strings_commit_ornament import reduce_ornaments
from solo_strings_commit_repair import apply_repairs, undeclared_changes
from solo_strings_commit_table import MovementPlan, load_commit_table
from solo_strings_file_facts import file_facts

_HERE: str = os.path.dirname(os.path.abspath(__file__))
_REPO: str = os.path.normpath(os.path.join(_HERE, "..", ".."))
_FOLDER: str = os.path.join(_REPO, "corpus", "sources", "bach")


def _twin_places(row: dict, grid: BarGrid) -> dict[int, set[str]]:
    places: dict[int, set[str]] = {}
    for twin in row["encoding"]["unison_twins"]:
        bar, at = locate(grid, twin["tick"])
        places.setdefault(bar, set()).add(f"{at_text(at)} {twin['pitch']}")
    return places


def _comparator_check(report: dict, row: dict, grid: BarGrid) -> dict:
    twins = _twin_places(row, grid)
    left, excused_twin, ornament = [], [], []
    for r in report["comparator"]["disagreeing_bars"]:
        if r["class"] == "ornament":
            ornament.append(r["bar"])
        elif not r["source_only"] and set(r["edition_only"]) <= twins.get(r["bar"], set()):
            excused_twin.append(r["bar"])
        else:
            left.append(r["bar"])
    expected = sorted(row["expected_disagreements"])
    return {"ok": sorted(left) == expected, "disagreeing": sorted(left), "expected": expected,
            "unexpected": sorted(set(left) - set(expected)), "expected_but_agreeing": sorted(set(expected) - set(left)),
            "ornament_bars": ornament, "unison_twin_bars": excused_twin,
            "grid_agrees": report["comparator"]["grid_agrees"], "edition_bars": report["comparator"]["edition_bars"]}


def _audit(conn: sqlite3.Connection, plan: MovementPlan, row: dict, unfolded: tuple[SourceNote, ...], data: bytes,
           comparator: str | None) -> tuple[dict, BarGrid]:
    facts, grid = file_facts(corpus_facts(conn, Triple(plan.catalog, plan.number, plan.ordinal)),
                             os.path.join(_FOLDER, plan.file), row["committed"]["sha256"], data, plan.metre,
                             unfolded, plan.instrument)
    source = dataclasses.replace(read_midi(data), notes=unfolded)
    files = audit_tool.comparator_files(audit_tool._TABLE, facts.triple) if comparator and not _cello(plan) else []
    score = read_comparator([os.path.join(comparator, f) for f in files], files) if files else None
    return audit_tool.audit_source(facts, row["committed"]["sha256"], source, score), grid


def check_row(conn: sqlite3.Connection, plan: MovementPlan, row: dict, cello: dict, comparator: str | None,
              dcml: str | None = None) -> dict:
    with open(os.path.join(_FOLDER, plan.file), "rb") as handle:
        data = handle.read()
    sha_ok = hashlib.sha256(data).hexdigest() == row["committed"]["sha256"]
    committed = read_midi(data)
    unfolded = unfold(committed.notes, row["fold"]["sections"])
    original, _ = played_source(plan, cello)
    notes, _ = apply_repairs(list(read_midi(original).notes), plan.repairs)
    notes, _ = reduce_ornaments(notes, plan.reduce)
    played, _ = merge_streams(notes)
    untouched, _ = merge_streams(list(read_midi(original).notes))
    report, grid = _audit(conn, plan, row, unfolded, data, comparator)
    result = {"triple": plan.label(), "sha_ok": sha_ok, "one_stream": {n.stream for n in committed.notes} == {(1, 0)},
              "unfolds_to_played": unfolded == played,
              "undeclared_changes": undeclared_changes(untouched, played, plan.repairs + plan.reduce),
              "played_bars": report["bars"]["source_bars"], "committed_bars": row["bars"]["committed_bars"],
              "bars_ok": report["bars"]["source_bars"] == row["bars"]["played_bars"],
              "repeats": report["repeats"]["summary"]}
    if report["comparator"] is not None:
        result["comparator"] = _comparator_check(report, row, grid)
    if _cello(plan) and dcml:
        score = read_dcml_comparator(Path(dcml), dcml_name(Path(dcml), plan.number, plan.ordinal))
        result["comparator"] = _comparator_check({"comparator": comparator_report(committed.notes, grid, score)},
                                                 row, grid)
    return result


def _cello(plan: MovementPlan) -> bool:
    """A cello row: its played source is cut from a whole-suite file."""
    return "suite" in plan.source


def passed(result: dict) -> bool:
    flags = [result["sha_ok"], result["one_stream"], result["unfolds_to_played"], result["bars_ok"],
             not result["undeclared_changes"]]
    comparator = result.get("comparator")
    return all(flags) and (comparator is None or (comparator["ok"] and comparator["grid_agrees"]))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate the committed BWV 1001-1012 sources (violin_prelude.md S5).")
    parser.add_argument("--db", required=True, help="the canonical corpus DB, opened read-only")
    parser.add_argument("--comparator", default=None, help="the comparator edition's scores root")
    parser.add_argument("--dcml", default=None, help="the DCML bach_solo corpus root: the cello's comparator")
    parser.add_argument("--table", default=os.path.join(_HERE, "solo_strings_commit.yaml"))
    parser.add_argument("--out", default=None, help="write the JSON report here")
    args = parser.parse_args(argv)
    header, plans = load_commit_table(args.table)
    with open(os.path.join(_FOLDER, "_manifest.yaml"), encoding="utf-8") as handle:
        rows = {r["committed"]["file"]: r for r in yaml.safe_load(handle)["movements"]}
    assert set(rows) == {p.file for p in plans}, "the manifest and the commit table name different files"
    cello = {"suites": header["cello"]["suites"], "split_table": os.path.join(_REPO, header["cello"]["split_table"])}
    conn = open_corpus(args.db)
    results = [check_row(conn, p, rows[p.file], cello, args.comparator, args.dcml) for p in plans]
    failed = [r["triple"] for r in results if not passed(r)]
    text = json.dumps({"movements": len(results), "failed": failed, "results": results}, indent=1)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text)
    print(f"{len(results) - len(failed)}/{len(results)} movements pass" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
