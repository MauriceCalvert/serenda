# lawcheck: M008 analysis tool -- which 1-based bars differ between two .note files of one piece
"""note_bar_diff -- the bars whose notes differ between two `.note` files (CSV offset,midi,duration,track,bar,...).

    .venv\\Scripts\\python.exe tools\\note_bar_diff.py <a.note> <b.note>

Prints the moved bars (1-based, as the file numbers them), the moved-note share, and per bar which tracks moved.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path


def _bars(path: Path) -> dict[int, set[tuple[str, str, str, str]]]:
    rows: dict[int, set[tuple[str, str, str, str]]] = defaultdict(set)
    with path.open(encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows[int(float(row["bar"]))].add((row["offset"], row["midi"], row["duration"], row["track"]))
    return rows


def main(argv: list[str]) -> int:
    a, b = _bars(Path(argv[0])), _bars(Path(argv[1]))
    moved = [bar for bar in sorted(set(a) | set(b)) if a.get(bar, set()) != b.get(bar, set())]
    total = sum(len(v) for v in a.values())
    changed = sum(len(a.get(bar, set()) ^ b.get(bar, set())) for bar in moved) // 2
    print(f"moved bars {len(moved)}: {moved}; ~{changed} of {total} notes ({100 * changed / max(total, 1):.1f}%)")
    for bar in moved:
        tracks = sorted({r[3] for r in a.get(bar, set()) ^ b.get(bar, set())})
        print(f"  bar {bar}: tracks {tracks}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
