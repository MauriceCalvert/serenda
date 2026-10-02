# lawcheck: M008 analysis tool -- T2's diagnostic ruler on composed trio-sonata .note files, beside Bach's figures
"""t2_trio_ruler -- the trio sonata's surface census on OUR pieces (T2: nvoice_parts.md S10.2; S3.4, S7.1 for Bach).

Per `.note` (CSV offset,midi,duration,track,bar,...; tracks 0, 1 the trebles, 2 the bass), sampled on a sixteenth
grid: the share of sounding time the trebles are INVERTED (treble II above treble I), crossings per 10 bars (a
change of which treble is above), the share in UNISON, the trebles' median gap, each part's silent-bar share, and
the bass's share of time ABOVE either treble. Bach (nvoice_parts.md S3.4, S7.1): trebles inverted 31.9%, 4.4
crossings / 10 bars, homes 2 semitones apart, silent bars p90 .048-.083. A diagnostic, never a target.

    .venv\\Scripts\\python.exe tools\\t2_trio_ruler.py <piece.note> [...]
"""
from __future__ import annotations

import csv
import statistics
import sys
from fractions import Fraction
from pathlib import Path

GRID = Fraction(1, 16)
BAR = Fraction(1)          # 4/4 in whole notes; the trio genre's metre


def _sounding(path: Path) -> tuple[dict[int, list[tuple[Fraction, Fraction, int]]], int]:
    parts: dict[int, list[tuple[Fraction, Fraction, int]]] = {0: [], 1: [], 2: []}
    bars = 0
    with path.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            on, dur = Fraction(row["offset"]), Fraction(row["duration"])
            parts[int(row["track"])].append((on, on + dur, int(row["midi"])))
            bars = max(bars, int(float(row["bar"])))
    return parts, bars


def _at(line: list[tuple[Fraction, Fraction, int]], t: Fraction) -> int | None:
    for on, off, pitch in line:
        if on <= t < off:
            return pitch
    return None


def measure(path: Path) -> str:
    parts, bars = _sounding(path)
    inverted = both = unison = crossings = bass_above = 0
    gaps: list[int] = []
    last_sign = 0
    t = Fraction(0)
    while t < bars * BAR:
        a, b, c = (_at(parts[p], t) for p in (0, 1, 2))
        if a is not None and b is not None:
            both += 1
            gaps.append(abs(a - b))
            inverted += b > a
            unison += a == b
            sign = (b > a) - (b < a)
            crossings += sign != 0 and last_sign != 0 and sign != last_sign
            last_sign = sign or last_sign
        if c is not None and ((a is not None and c > a) or (b is not None and c > b)):
            bass_above += 1
        t += GRID
    silent = {p: sum(1 for bar in range(bars) if not any(on < (bar + 1) * BAR and off > bar * BAR
                                                         for on, off, _ in parts[p])) / bars for p in parts}
    return (f"{path.name}: {bars} bars; trebles inverted {inverted / max(both, 1):.0%}, crossings "
            f"{10 * crossings / bars:.1f}/10 bars, unison {unison / max(both, 1):.0%}, median gap "
            f"{statistics.median(gaps) if gaps else 0}; bass above a treble {bass_above}; silent bars "
            f"{' '.join(f'p{p}={silent[p]:.2f}' for p in parts)}")


def main(argv: list[str]) -> int:
    for arg in argv:
        print(measure(Path(arg)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
