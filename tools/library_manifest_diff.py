# lawcheck: M008 analysis tool -- M3c.1's library diff: two sweeps' manifests, subject order and countersubjects compared
"""library_manifest_diff -- per 2-voice frame, two manifest roots compared row by row over the library a draw sees
(`_library_rows`): is the SUBJECT sequence identical (stems included), and which rows' countersubject changed.

    .venv\\Scripts\\python.exe tools\\library_manifest_diff.py <root A> <root B> [--frames ...]

A root is the committed library (`data/counterpoint/subjects`) or a sweep's output folder holding one folder per frame.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from subject_source_dcp_select import _library_rows

FRAMES = ("4-4_1bar_bar_2v_line", "4-4_2bar_bar_2v_line", "4-4_1bar_bar_2v", "4-4_2bar_bar_2v")
CS_FIELDS = ("cs_degrees", "cs_durations", "cs_pitch_levels", "cs_alteration")


def _rows(root: Path, frame: str) -> list[dict]:
    path = root / frame / "subject_prizes.yaml"
    manifest = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    return list(_library_rows(manifest=manifest, manifest_path=path))


def _subject(row: dict) -> tuple:
    return (row.get("stem"), str(row.get("subject_degrees")), str(row.get("subject_durations")),
            str(row.get("subject_pitch_levels")))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("a", type=Path)
    ap.add_argument("b", type=Path)
    ap.add_argument("--frames", default=",".join(FRAMES))
    ns = ap.parse_args(argv)
    for frame in ns.frames.split(","):
        ra, rb = _rows(ns.a, frame), _rows(ns.b, frame)
        same_subjects = [_subject(r) for r in ra] == [_subject(r) for r in rb]
        cs_changed = [a.get("stem") for a, b in zip(ra, rb)
                      if _subject(a) == _subject(b) and any(a.get(k) != b.get(k) for k in CS_FIELDS)]
        other = sum(1 for a, b in zip(ra, rb) if a != b) - len(cs_changed)
        print(f"{frame}: rows {len(ra)}/{len(rb)}; subject sequence {'IDENTICAL' if same_subjects else 'DIFFERS'}; "
              f"countersubject changed {len(cs_changed)}; other row differences {other}")
        for stem in cs_changed:
            print(f"    cs changed: {stem}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
