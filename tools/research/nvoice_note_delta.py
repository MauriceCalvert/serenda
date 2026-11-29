"""nvoice_note_delta -- the S1 delta classifier: two compose output folders, BEFORE and AFTER, compared piece by
piece against a stage's LISTED cells (S1.1a build plan, "Commit R" step 5; every later S1 stage's confirming
composes read it the same way).

    .venv\\Scripts\\python.exe tools\\research\\nvoice_note_delta.py --before <dir> --after <dir>
    .venv\\Scripts\\python.exe tools\\research\\nvoice_note_delta.py --before <dir> --after <dir> --listed <file.yaml> --out <file.yaml>

A PIECE is a `.note` file's stem. Its notes are read with `common.note_parse.parse_note` and keyed (bar, track): a
CELL changes when its multiset of (offset, midi, duration) rows differs, by as many notes as `nvoice_cells.changed`
counts (the nvoice reporters' shared cell arithmetic). A changed cell is LISTED (named in the
listed set) or UNLISTED; a listed cell that did not change is LISTED-UNCHANGED. A piece's verdict, the first that
applies: `missing` (its `.note` is in one folder only, or a listed piece is in neither), `unlisted`,
`listed_unchanged`, `listed` (every change listed and every listed cell changed), `identical`. The first three
FAIL, and the tool exits 1 when any piece fails: a stage's prediction is exact both ways -- an unlisted delta is a
hard stop, and so is a listed bar that did not move.

The listed set (`--listed`; absent = nothing listed) is YAML, `{schema: note_delta_listed, version: 1, pieces:
{<stem>: [[bar, track], ...]}}`, read strictly (`load_listed`). Beside the verdict, REPORTED and never judged: the
`.brief` lines each side has that the other lacks, and the `.trace` lines likewise, counted per line PREFIX (the
line's first token once the trace tree's glyphs are stripped), because a stage's non-note deltas are its own
column to read, not this tool's to rule on.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path
from typing import Mapping, Sequence

import yaml

import nvoice_cells
from common.note_parse import parse_note

NOTE, BRIEF, TRACE = ".note", ".brief", ".trace"
NOTE_COLUMNS = ("offset", "midi", "duration", "track", "bar")    # the columns a cell is read from
IDENTICAL, LISTED, UNLISTED, LISTED_UNCHANGED, MISSING = (
    "identical", "listed", "unlisted", "listed_unchanged", "missing")
FAILING = (MISSING, UNLISTED, LISTED_UNCHANGED)
LISTED_SCHEMA, LISTED_VERSION, LISTED_KEYS = "note_delta_listed", 1, ("schema", "version", "pieces")
TREE_GLYPHS = " \t\u2502\u251c\u2514\u2500"   # the trace tree's rules: vertical, tee, corner, horizontal

Cell = tuple[int, int]   # (bar, track)


def note_cells(path: Path) -> dict[Cell, Counter]:
    """A `.note` file's rows, keyed (bar, track), each cell a multiset of (offset, midi, duration)."""
    _header, rows = parse_note(path)
    out: dict[Cell, Counter] = {}
    for row in rows:
        assert all(row.get(column) for column in NOTE_COLUMNS), (
            f"note_delta: {path} has a row {row} without one of {NOTE_COLUMNS} -- not a composed .note")
        out.setdefault((int(row["bar"]), int(row["track"])), Counter())[
            (row["offset"], row["midi"], row["duration"])] += 1
    return out


def text_lines(*, text: str) -> Counter:
    """A text's non-blank lines, as a multiset."""
    return Counter(line for line in text.splitlines() if line.strip())


def _lines(path: Path) -> Counter:
    return text_lines(text=path.read_text(encoding="utf-8")) if path.is_file() else Counter()


def brief_delta(before: Path, after: Path) -> dict[str, list[str]]:
    """The `.brief` lines only BEFORE has (removed) and only AFTER has (added); a file absent reads as empty."""
    was, now = _lines(before), _lines(after)
    return {"removed": sorted((was - now).elements()), "added": sorted((now - was).elements())}


def prefix(line: str) -> str:
    """A trace line's group: its first token once the tree glyphs are stripped."""
    return (line.strip(TREE_GLYPHS).split() or [""])[0]


def prefix_delta(*, was: Counter, now: Counter) -> dict[str, dict[str, int]]:
    """Per line prefix, how many lines only *was* has (removed) and only *now* has (added) -- the `.trace` delta's
    one statement, read by `trace_delta` over two files and by S1.5a's reporter over two in-process traces."""
    removed, added = Counter(prefix(line) for line in (was - now).elements()), Counter(
        prefix(line) for line in (now - was).elements())
    return {key: {"removed": removed[key], "added": added[key]} for key in sorted({*removed, *added})}


def trace_delta(before: Path, after: Path) -> dict[str, dict[str, int]]:
    """Per line prefix, how many `.trace` lines only BEFORE has (removed) and only AFTER has (added)."""
    return prefix_delta(was=_lines(path=before), now=_lines(path=after))


def verdict(*, missing: bool, unlisted: Sequence[Cell], unchanged: Sequence[Cell], changed: Sequence[Cell]) -> str:
    """The piece's verdict, the first that applies (module docstring)."""
    ordered = ((missing, MISSING), (unlisted, UNLISTED), (unchanged, LISTED_UNCHANGED), (changed, LISTED))
    return next((name for applies, name in ordered if applies), IDENTICAL)


def classify_piece(stem: str, *, before: Path, after: Path, listed: set[Cell]) -> dict[str, object]:
    """One piece: its changed cells against its listed ones, and its .brief/.trace deltas."""
    paths = (before / f"{stem}{NOTE}", after / f"{stem}{NOTE}")
    present = all(path.is_file() for path in paths)
    was, now = (note_cells(paths[0]), note_cells(paths[1])) if present else ({}, {})
    moved = {cell: nvoice_cells.changed(before=was.get(cell, Counter()), after=now.get(cell, Counter()))
             for cell in {*was, *now}}
    changed = sorted(cell for cell, count in moved.items() if count)
    unlisted = [cell for cell in changed if cell not in listed]
    unchanged = sorted(cell for cell in listed if cell not in changed) if present else []
    return {"piece": stem, "verdict": verdict(missing=not present, unlisted=unlisted, unchanged=unchanged,
                                              changed=changed),
            "changed": [[bar, track, moved[(bar, track)]] for bar, track in changed],
            "unlisted": [list(cell) for cell in unlisted], "listed_unchanged": [list(cell) for cell in unchanged],
            "brief": brief_delta(before / f"{stem}{BRIEF}", after / f"{stem}{BRIEF}"),
            "trace": trace_delta(before / f"{stem}{TRACE}", after / f"{stem}{TRACE}")}


def load_listed(path: Path | None) -> dict[str, set[Cell]]:
    """The listed cells per piece stem, read strictly; None = nothing listed."""
    if path is None:
        return {}
    body = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(body, dict) and sorted(body) == sorted(LISTED_KEYS) and body["schema"] == LISTED_SCHEMA and (
        body["version"] == LISTED_VERSION) and isinstance(body["pieces"], dict), (
        f"note_delta: {path} must be exactly {{schema: {LISTED_SCHEMA}, version: {LISTED_VERSION}, pieces: "
        f"{{<stem>: [[bar, track], ...]}}}}")
    out: dict[str, set[Cell]] = {}
    for stem, cells in body["pieces"].items():
        assert isinstance(stem, str) and isinstance(cells, list) and all(
            isinstance(cell, list) and len(cell) == 2 and all(type(v) is int and v >= 0 for v in cell)
            for cell in cells), f"note_delta: {path}: piece {stem!r} lists {cells!r}, not [[bar, track], ...] integers"
        out[stem] = {(cell[0], cell[1]) for cell in cells}
    return out


def classify(*, before: Path, after: Path, listed: Mapping[str, set[Cell]]) -> list[dict[str, object]]:
    """Every piece either folder holds, or the listed set names, in stem order."""
    assert before.is_dir() and after.is_dir(), f"note_delta: {before} and {after} must both be folders"
    stems = sorted({path.stem for folder in (before, after) for path in folder.glob(f"*{NOTE}")} | set(listed))
    return [classify_piece(stem, before=before, after=after, listed=set(listed.get(stem, set()))) for stem in stems]


def failures(pieces: Sequence[Mapping[str, object]]) -> list[str]:
    """The pieces whose verdict fails, with it."""
    return [f"{piece['piece']}: {piece['verdict']}" for piece in pieces if piece["verdict"] in FAILING]


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Classify the .note deltas between two compose folders.")
    ap.add_argument("--before", type=Path, required=True)
    ap.add_argument("--after", type=Path, required=True)
    ap.add_argument("--listed", type=Path, default=None, help="the listed cells (YAML); absent = nothing listed")
    ap.add_argument("--out", type=Path, default=None, help="write the full report here (YAML)")
    args = ap.parse_args(argv)
    pieces = classify(before=args.before, after=args.after, listed=load_listed(args.listed))
    if args.out is not None:
        args.out.write_text(yaml.safe_dump(pieces, sort_keys=False, width=120), encoding="utf-8")
    for piece in pieces:
        print(f"{piece['verdict']:>16}  {piece['piece']}  changed {len(piece['changed'])} cells  "
              f"unlisted {piece['unlisted']}  listed_unchanged {piece['listed_unchanged']}")
    failed = failures(pieces)
    print(f"{len(pieces)} pieces, {len(failed)} failing: {failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
