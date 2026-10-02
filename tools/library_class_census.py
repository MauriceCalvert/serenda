# lawcheck: M008 analysis tool -- M3c.1's library census: the metric-class count of every listed row's kept countersubject
"""library_class_census -- per 2-voice frame, `subject_dcp_class.pair_class_count` over every row a draw sees
(`subject_source_dcp_select._library_rows`), from a manifest folder (the committed library, or a sweep's output).

    .venv\\Scripts\\python.exe tools\\library_class_census.py <library root> [--frames 4-4_1bar_bar_2v_line,...]

Prints, per frame: rows, rows with count > 0, the total, and the CS rhythmic-life median; writes `<stem>.tsv` per frame
beside nothing (stdout only) -- a measurement, no write.
"""
from __future__ import annotations

import argparse
import statistics
import sys
from pathlib import Path
from types import SimpleNamespace

import yaml

from subject_generator.subject_dcp_class import pair_class_count
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_rhythm_life import DOVETAIL_WEIGHT, RHYTHM_VARIETY_WEIGHT
from subject_generator.subject_dcp_triple_gate import cs_rhythm_life_metrics
from subject_source_dcp_select import _library_rows

FRAMES = ("4-4_1bar_bar_2v_line", "4-4_2bar_bar_2v_line", "4-4_1bar_bar_2v", "4-4_2bar_bar_2v")
OTHER = {"major": "Am", "minor": "C"}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--frames", default=",".join(FRAMES))
    ns = ap.parse_args(argv)
    for frame in ns.frames.split(","):
        manifest = yaml.load((ns.root / frame / "subject_prizes.yaml").read_text(encoding="utf-8"),
                             Loader=yaml.CSafeLoader)
        counts: list[int] = []
        lives: list[int] = []
        for row in _library_rows(manifest=manifest, manifest_path=ns.root / frame / "subject_prizes.yaml"):
            pair, _ = pair_from_survivor(row, manifest["frame"])
            mode = "minor" if pair.home_key.endswith("m") else "major"
            brief = SimpleNamespace(home_key=pair.home_key, subject_key_path=[OTHER[mode]])
            counts.append(pair_class_count(pair=pair, brief=brief))
            dovetail, changes = cs_rhythm_life_metrics(pair=pair)
            lives.append(dovetail * DOVETAIL_WEIGHT + changes * RHYTHM_VARIETY_WEIGHT)
            print(f"{frame}\t{row.get('stem')}\t{counts[-1]}", file=sys.stderr)
        print(f"{frame}: rows {len(counts)}, with members {sum(1 for c in counts if c)}, total {sum(counts)}, "
              f"life median {statistics.median(lives) if lives else 0}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
