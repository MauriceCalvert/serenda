# lawcheck: M008 a measurement script (analysis tool, operator ruling 2026-08-18)
"""S1(d) of the Fortspinnung build: the cost of ONE window gate -- the pair gate (`check_piece` at pair-gate strictness),
as `weave_window_gate.window_faults` runs it -- on 6-bar windows of a composed piece's `.note`, so the spun episode's
per-gap node budget is registered before the generator is written.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\time_window_gate.py <file.note> [bars=6]
"""
from __future__ import annotations

import csv
import statistics
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.path[:0] = ["src", "."]
from checker.pair_scope import PAIR_DEFAULT  # noqa: E402
from checker.piece_checker import check_piece  # noqa: E402
from common.constants import FULL_MIDI_RANGE  # noqa: E402
from common.domain import Note  # noqa: E402


def notes_of(path: Path) -> list[Note]:
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return [Note(pitch=int(r["midi"]), onset=Fraction(r["offset"]).limit_denominator(192),
                 duration=Fraction(r["duration"]).limit_denominator(192), voice=int(r["track"]), degree=1,
                 local_key="C") for r in rows]


def main(argv: list[str]) -> int:
    notes = notes_of(Path(argv[0]))
    bars = int(argv[1]) if len(argv) > 1 else 6
    end = max(n.onset for n in notes)
    compass = dict.fromkeys({n.voice for n in notes}, FULL_MIDI_RANGE)
    times: list[float] = []
    for start in range(0, int(end) - bars, 1):
        window = [n for n in notes if start <= n.onset < start + bars]
        t0 = time.perf_counter()
        check_piece(notes=window, metre=(4, 4), voice_ranges=compass, pairs=PAIR_DEFAULT)
        times.append((time.perf_counter() - t0) * 1000)
    print(f"{len(times)} windows of {bars} bars: median {statistics.median(times):.1f} ms, "
          f"p90 {sorted(times)[int(0.9 * len(times))]:.1f} ms, max {max(times):.1f} ms")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
