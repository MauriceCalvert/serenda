"""Assemble the MULTI-PART blind read (workflow/runbook.md S5, "The multi-part blind read"; docs/Tier3_Design/
nvoice_parts.md S8.3): the composed `.note` copied to a neutral name, and the runbook's verbatim prompt carrying the
piece's FORMATION line, read from the `<stem>.formation` sidecar the driver wrote beside the `.note`.

Usage:
    .venv\\Scripts\\python.exe tools\\bob_sheet.py <piece.note> <out_dir> [--name piece_X]

Writes `<out_dir>/<name>.note` (byte for byte the composed file) and `<out_dir>/<name>.prompt.txt`, and prints the
prompt. The line is the piece's as composed: a piece with no sidecar (composed before the parts core's K9c) is
REFUSED -- compose it again -- and there is no fallback to its `.brief` (the line is never hand-made). A piece of ONE
part is REFUSED: the solo protocols (runbook S1) read those, and this protocol is not theirs.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path
from typing import Sequence

from annotation.formation_line import PREFIX, SEPARATOR

REPO: Path = Path(__file__).resolve().parent.parent
DEFAULT_NAME: str = "piece_A"
SIDECAR_SUFFIX: str = ".formation"
# The runbook's prompt sentence (S5, the multi-part blind read), character for character. Its placeholders are
# filled by `prompt_for`, in one pass.
PROMPT: str = (
    "You are BOB. Read `<repo>/workflow/bob.md` first. Then read ONE piece, `<path>/piece_X.note` (CSV "
    "offset,midi,duration,track,bar,beat,pitch). Its score information: `<the formation line>`. Read EVERY note, "
    "bar by bar. Open no other file and do not search the disk. Answer bob.md's questions, faults most serious "
    "first, each with its 1-based bars.")
_PLACEHOLDERS: tuple[str, ...] = ("<repo>", "<path>", "piece_X", "<the formation line>")
_NAME_FORBIDS: tuple[str, ...] = ("/", "\\", ".")   # a path separator, or a dot (`.` and `..` among them)


def formation_line_of(note: Path) -> str:
    """The piece's FORMATION line, from the `<stem>.formation` sidecar beside *note*."""
    sidecar = note.parent / f"{note.stem}{SIDECAR_SUFFIX}"
    assert sidecar.is_file(), (
        f"{note}: no {sidecar.name} beside it. The driver writes a composed piece's FORMATION line there since the "
        f"parts core's K9c, so a piece composed before K9c has none: compose the piece again. The line is never "
        f"hand-written and never rebuilt from the .brief (nvoice_parts.md S8.3)")
    lines = sidecar.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 and lines[0].startswith(PREFIX), (
        f"{sidecar}: not a FORMATION sidecar (one line starting {PREFIX!r}), got {lines!r}; compose the piece again")
    return lines[0]


def is_one_part(line: str) -> bool:
    """A line naming ONE track: a single group of a single track (`formation: track 0 cello`)."""
    return SEPARATOR not in line and line.startswith(f"{PREFIX}track ")


def prompt_for(*, copy: Path, line: str) -> str:
    """The runbook's prompt with the repository, the neutral copy's folder and name, and the line filled in."""
    values = {"<repo>": REPO.as_posix(), "<path>": copy.parent.resolve().as_posix(), "piece_X": copy.stem,
              "<the formation line>": line}
    assert all(PROMPT.count(key) == 1 for key in _PLACEHOLDERS), f"PROMPT must hold each of {_PLACEHOLDERS} once"
    return re.sub("|".join(re.escape(key) for key in _PLACEHOLDERS), lambda m: values[m.group(0)], PROMPT)


def assemble(*, note: Path, out_dir: Path, name: str = DEFAULT_NAME) -> str:
    """Copy *note* to `<out_dir>/<name>.note`, write the prompt to `<out_dir>/<name>.prompt.txt`, return the prompt."""
    assert note.is_file() and note.suffix == ".note", f"{note}: no such .note"
    assert name and not any(bad in name for bad in _NAME_FORBIDS), (
        f"--name {name!r}: a neutral name is one path component with no {list(_NAME_FORBIDS)} (e.g. {DEFAULT_NAME})")
    assert note.stem.lower() not in name.lower(), (
        f"--name {name!r} carries the piece's stem {note.stem!r}; the read is blind, so the copy's name must not name "
        f"the genre, key or seed (e.g. {DEFAULT_NAME})")
    line = formation_line_of(note)
    assert not is_one_part(line), (
        f"{note}: {line!r} names ONE part. A single-part piece is read by its SOLO protocol (workflow/runbook.md S1, "
        f"the 'unaccompanied <instrument>' prompt), never this multi-part one (nvoice_parts.md S8.3)")
    copy, prompt_path = out_dir / f"{name}.note", out_dir / f"{name}.prompt.txt"
    taken = [str(p) for p in (copy, prompt_path) if p.exists()]
    assert not taken, f"{taken} already exist; bob_sheet never overwrites: pick another --name or <out_dir>"
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(note, copy)
    prompt = prompt_for(copy=copy, line=line)
    prompt_path.write_text(prompt + "\n", encoding="utf-8")
    return prompt


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Assemble the multi-part blind read (workflow/runbook.md S5).")
    parser.add_argument("note", type=Path, help="the composed <stem>.note, its <stem>.formation beside it")
    parser.add_argument("out_dir", type=Path, help="the folder the neutral copy and its prompt are written to")
    parser.add_argument("--name", default=DEFAULT_NAME, help=f"the neutral name (default {DEFAULT_NAME})")
    args = parser.parse_args(argv)
    # The line carries a middle dot; a Windows console's code page may not encode it.
    sys.stdout.reconfigure(errors="backslashreplace")
    print(assemble(note=args.note, out_dir=args.out_dir, name=args.name))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
