"""Q1's readers: `diff` two composes of one set byte for byte, and read a set-B compose against `publish/`.

`diff` compares every file byte for byte, except what a re-compose legitimately changes: an `.mxl` is
compared member by member (a zip stamps its members with the write time), an engraving (`.ly`, the
`.mxl`'s members) with its compose date masked (`output.engrave` prints today's yy/mm/dd, so a before
and an after composed on different days differ there and nowhere else), and the compose logs are
compared with the output root replaced, their lines sorted (they carry the folder and the worker
order) and a traceback's frames dropped (a refusal is its message, not its line numbers). `published` reads each recomposed bundle's `.note` against the bundle's own -- the check
`publish_folder` makes at publish time and nothing makes after it.
"""
from __future__ import annotations

import difflib
import re
import zipfile
from pathlib import Path

import publish_folder
from publisher._paths import PUBLISH_DIR

LOG_PREFIX = "_compose_"
# Kept by `q1_compose.compose` in its output folder from its start until a valid finish (an unfinished run, or one in
# which an item hung, crashed or ran out of memory): both readers here refuse a folder that holds it.
INVALID_MARKER = "_q1_INVALID.txt"
SHOWN_DIFF_LINES = 40
TEXT_SUFFIXES = (".note", ".formation", ".lines", ".brief", ".trace", ".ly", ".txt", ".yaml", ".csv", ".artefacts", "")
COMPOSE_DATE = re.compile(rb"\b\d{2}/\d{2}/\d{2}\b")


def _undated(data: bytes) -> bytes:
    """An engraving with its compose date masked: the only yy/mm/dd token an engraving carries."""
    return COMPOSE_DATE.sub(b"<DATE>", data)


def _members(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as z:
        return {n: _undated(z.read(n)) for n in z.namelist()}


def _same(rel: Path, before: Path, after: Path) -> bool:
    if rel.suffix == ".mxl":              # a zip's timestamps move on every write: compare its members
        return _members(before) == _members(after)
    if rel.suffix == ".ly":
        return _undated(before.read_bytes()) == _undated(after.read_bytes())
    if rel.name.startswith(LOG_PREFIX):   # logs carry the output root and worker order: compare rooted and sorted
        return _log_lines(before) == _log_lines(after)
    return before.read_bytes() == after.read_bytes()


def _log_lines(path: Path) -> list[str]:
    """A log's lines, rooted and sorted, with a traceback's frames dropped: a refusal is compared by its log
    lines and its exception MESSAGE (unindented), never by the source lines and line numbers its frames quote,
    which move whenever a stage edits code (every frame line is indented)."""
    root = str(path.parent.parent.resolve())
    lines = path.read_text(encoding="utf-8").replace(root, "<ROOT>").splitlines()
    return sorted(line for line in lines if not line.startswith(" "))


def _assert_valid(folder: Path) -> None:
    """Refuse a compose folder `q1_compose` left marked: unfinished, or an item hung, crashed or starved."""
    marker: Path = folder / INVALID_MARKER
    assert not marker.is_file(), (
        f"{marker}: this compose is INVALID and is never read -- its missing or partial pieces would read as moved "
        f"or refused ones. It says: {marker.read_text(encoding='utf-8').strip()!r}. Recompose it with memory to spare")


def diff(before: Path, after: Path) -> int:
    _assert_valid(before)
    _assert_valid(after)
    rel_b = {p.relative_to(before) for p in before.rglob("*") if p.is_file()}
    rel_a = {p.relative_to(after) for p in after.rglob("*") if p.is_file()}
    for rel in sorted(rel_b ^ rel_a):
        print(f"{'BEFORE' if rel in rel_b else 'AFTER'} only: {rel}")
    moved: dict[str, int] = {}
    for rel in sorted(rel_b & rel_a):
        if _same(rel, before / rel, after / rel):
            continue
        moved[rel.suffix] = moved.get(rel.suffix, 0) + 1
        print(f"DIFF: {rel}")
        if rel.suffix in TEXT_SUFFIXES and not rel.name.startswith(LOG_PREFIX):
            lines = [(r / rel).read_text(encoding="utf-8", errors="replace").splitlines() for r in (before, after)]
            for line in list(difflib.unified_diff(*lines, lineterm="", n=0))[:SHOWN_DIFF_LINES]:
                print(f"    {line}")
    print(f"identical files: {len(rel_b & rel_a) - sum(moved.values())}; differing by extension: {moved or 'none'}")
    return 1 if moved or rel_b ^ rel_a else 0


def _verdict(dest: Path, bundle: Path) -> str:
    """IDENTICAL, MOVES, or REFUSED (the tree could not compose the bundle's brief: its log says why)."""
    composed = sorted(dest.glob("*.note"))
    assert len(composed) <= 1, f"{dest} holds {len(composed)} .note files; a bundle composes one piece"
    if not composed:
        return f"REFUSED (see {dest / (LOG_PREFIX + 'stderr.txt')})"
    return "IDENTICAL" if composed[0].read_bytes() == publish_folder._piece(bundle)[1].read_bytes() else "MOVES"


def published(out_dir: Path) -> int:
    _assert_valid(out_dir)
    verdicts = []
    for bundle in sorted(p for p in PUBLISH_DIR.iterdir() if p.is_dir()):
        dests = sorted(d for d in out_dir.glob(f"*_{bundle.name}") if d.is_dir())
        assert len(dests) == 1, f"{out_dir}: {len(dests)} composes of {bundle.name}; compose set B there first"
        verdicts.append(_verdict(dests[0], bundle))
        print(f"{verdicts[-1].split(' ')[0]:9}  {bundle.name}  {verdicts[-1].partition(' ')[2]}".rstrip())
    return 0 if all(v == "IDENTICAL" for v in verdicts) else 1
