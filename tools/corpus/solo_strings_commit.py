r"""Write the committed source of BWV 1001-1012: one MIDI file per movement plus its manifest.

    .venv\Scripts\python.exe tools\corpus\solo_strings_commit.py
        [--table tools\corpus\solo_strings_commit.yaml] [--out corpus\sources\bach] [--cello-suites DIR]

violin_prelude.md S5 is the specification (operator rulings 2026-09-23). For every row of the commit
table the played source is read -- a violin movement's E: file, a cello movement re-split from its
whole-suite file (the folder named by the table's `cello.suites`, or --cello-suites) -- sha-checked,
repaired to the NBA where the NBA reads against it, its played-out ornaments reduced to the written
notes, its streams merged onto ONE actuator, its written-out repeats folded, and written as
`bwvNNNN_OO.mid` (`solo_strings_commit_movement`). `_manifest.yaml` records every row: what was read,
what was changed and on what evidence, the fold map, the bars -- and the E: files it supersedes.

The output folder is this tool's: it rewrites the files the table names and the manifest, refuses a
`.mid` there that the table does not name (a stale file would stay in the build's roster), and never
touches `_readme.md`. Deterministic: the same table and sources give the same bytes.

The two TABLES the manifest names (this tool's commit table and the cello split table) are stamped by
`canonical_inputs.text_digest_of` -- hashed as git stores them, every CRLF read as LF -- so a re-run in
a checkout where git wrote them CRLF writes the same manifest, and the manifest (itself a build input)
does not plan a rebuild for a line-ending change. The `.mid` shas stay raw.
"""
from __future__ import annotations

import argparse
import os
import sys

from corpus.tools.canonical.canonical_inputs import text_digest_of
from solo_strings_commit_manifest import manifest_document
from solo_strings_commit_movement import commit_movement
from solo_strings_commit_table import MovementPlan, load_commit_table

_HERE: str = os.path.dirname(os.path.abspath(__file__))
_REPO: str = os.path.normpath(os.path.join(_HERE, "..", ".."))
_TABLE: str = os.path.join(_HERE, "solo_strings_commit.yaml")
_OUT: str = os.path.join(_REPO, "corpus", "sources", "bach")
_MANIFEST: str = "_manifest.yaml"


def supersedes(plans: tuple[MovementPlan, ...], also: list[dict]) -> list[dict]:
    """Every E: file a committed movement replaces in the build's roster (source_exclusions.yaml)."""
    rows = [({"path": p.source["path"], "sha256": p.source["sha256"]} if "path" in p.source
             else dict(p.source["superseded"])) | {"by": p.file} for p in plans]
    return rows + list(also)


def commit_all(table: str, out: str, cello_suites: str | None) -> list[str]:
    header, plans = load_commit_table(table)
    assert os.path.isdir(out), f"output folder {out} not found -- create corpus\\sources\\bach first"
    stale = sorted(set(f for f in os.listdir(out) if f.endswith(".mid")) - {p.file for p in plans})
    assert not stale, f"{out} holds .mid files the commit table does not name: {stale}"
    split_table = os.path.join(_REPO, header["cello"]["split_table"])
    cello = {"suites": cello_suites or header["cello"]["suites"], "split_table": split_table}
    also = header.pop("also_superseded", [])
    header["cello"] = dict(header["cello"]) | {"split_table_sha256": text_digest_of(split_table)}
    rows = []
    for plan in plans:
        data, row = commit_movement(plan, cello)
        with open(os.path.join(out, plan.file), "wb") as handle:
            handle.write(data)
        rows.append(row)
    text = manifest_document(header, text_digest_of(table), rows, supersedes(plans, also))
    with open(os.path.join(out, _MANIFEST), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return [p.file for p in plans] + [_MANIFEST]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Write the committed BWV 1001-1012 sources (violin_prelude.md S5).")
    parser.add_argument("--table", default=_TABLE, help="the commit table (YAML)")
    parser.add_argument("--out", default=_OUT, help="the committed source folder")
    parser.add_argument("--cello-suites", default=None, help="the folder holding bwv1007.mid .. bwv1012.mid")
    args = parser.parse_args(argv)
    written = commit_all(args.table, args.out, args.cello_suites)
    print(f"wrote {len(written)} files to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
