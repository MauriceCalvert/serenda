# lawcheck: M008 a measurement script: one function per statistic (analysis tool, operator ruling 2026-08-18)
"""The S1 prediction's per-PART reads (design_fortspinnung.md S3) that `our_episodes.py` does not make, over the same
episodes (its JSON) and the same `.note` files:

- RESTATED: a part stating one half-bar cell three or more times in a row (half-bar-unit lap runs of >= 3 laps), and
  the share of all lap runs (any unit) of 4+ laps;
- VERBATIM S: the share of episode half bars in which some part sounds the subject's head or tail half verbatim (the
  same onsets inside the half bar, the same diatonic steps; transposition free);
- DISTINCT CELLS: per part per episode of >= 2 bars, how many different half-bar cells it sounds (onsets + steps);
- SEAM LEAPS: a part's leap across a half-bar line inside an episode wider than a major sixth (9 semitones, the join
  reach `weave_place.home_seat` keeps);
- the PEDAL (the lowest part by mean pitch, every piece): 8-note windows inside a fifth, attacks per beat.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\spin_measures.py <our_episodes json> <file.note> ...
"""
from __future__ import annotations

import json
import statistics
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bach_episodes as be  # noqa: E402
import our_episodes as oe  # noqa: E402

BAR = Fraction(1)
HALF = BAR / 2
JOIN = 9


def cell(line, t: Fraction) -> tuple | None:
    """The half bar [t, t+HALF) of a line: (onset offsets, diatonic steps) of the notes starting in it."""
    ns = [n for n in line if t <= n.onset < t + HALF]
    if not ns:
        return None
    return tuple(n.onset - t for n in ns), tuple(b.pos - a.pos for a, b in zip(ns, ns[1:]))


def subject_halves(lines) -> set[tuple]:
    first = {t: ln[0].onset for t, ln in lines.items()}
    lead = min(first, key=first.get)
    start = first[lead]
    return {c for c in (cell(lines[lead], start), cell(lines[lead], start + HALF)) if c is not None}


def measure(path: Path, episodes: list[dict]) -> dict:
    parts, _metre = oe.read_note(path)
    lines = be.lines_of(parts)
    s_halves = subject_halves(lines)
    halves, verbatim, cells, leaps, seams = 0, 0, [], 0, 0
    restated, half_runs, runs, four_plus = 0, 0, 0, 0
    for e in (e for e in episodes if e["kind"] == "middle"):
        lo, hi = Fraction(e["lo"]).limit_denominator(192), Fraction(e["hi"]).limit_denominator(192)
        t = -(-lo // HALF) * HALF
        per_part: dict[int, set] = {p: set() for p in lines}
        while t + HALF <= hi:
            halves += 1
            got = {p: cell(ln, t) for p, ln in lines.items()}
            verbatim += any(c in s_halves for c in got.values() if c is not None)
            for p, c in got.items():
                if c is not None:
                    per_part[p].add(c)
                before = [n for n in lines[p] if n.onset < t]
                after = [n for n in lines[p] if t <= n.onset < t + HALF / 2]
                if before and after and before[-1].end >= t - HALF / 4 and t > lo:
                    seams += 1
                    leaps += abs(after[0].midi - before[-1].midi) > JOIN
            t += HALF
        if e["bars"] >= 2:
            cells.extend(len(v) for v in per_part.values() if v)
        for p, rs in e["laps"].items():
            for r in rs:
                runs += 1
                four_plus += r["laps"] >= 4
                if Fraction(r["unit"]).limit_denominator(192) == HALF:
                    half_runs += 1
                    restated += r["laps"] >= 3
    return {"halves": halves, "verbatim": verbatim, "cells": cells, "leaps": leaps, "seams": seams,
            "restated": restated, "half_runs": half_runs, "runs": runs, "four_plus": four_plus}


def pedal(path: Path, episodes: list[dict]) -> tuple[list[float], list[float]]:
    parts, _metre = oe.read_note(path)
    lines = be.lines_of(parts)
    low = min(lines, key=lambda p: statistics.mean(n.midi for n in lines[p]))
    fifth, per_beat = [], []
    for e in (e for e in episodes if e["kind"] == "middle"):
        st = e["parts"][str(low)] if str(low) in e["parts"] else e["parts"][low]
        if st["inside_fifth"] is not None:
            fifth.append(st["inside_fifth"])
        per_beat.append(st["per_beat"])
    return fifth, per_beat


def main(argv: list[str]) -> int:
    results = {r["movement"]: r for r in json.loads(Path(argv[0]).read_text(encoding="utf-8"))}
    total: dict[str, float] = {}
    cells: list[int] = []
    fifth, per_beat = [], []
    for name in argv[1:]:
        path = Path(name)
        eps = results[path.stem]["episodes"]
        m = measure(path, eps)
        f, b = pedal(path, eps)
        fifth += f
        per_beat += b
        cells += m.pop("cells")
        for k, v in m.items():
            total[k] = total.get(k, 0) + v
        print(f"{path.stem}: {m}")
    print(f"RESTATED (a half-bar cell 3+ times in a row): {total['restated']} of {total['half_runs']} half-bar runs; "
          f"runs of 4+ laps {total['four_plus']} of {total['runs']} ({total['four_plus'] / max(1, total['runs']):.2f})")
    print(f"VERBATIM S half bars: {total['verbatim']} of {total['halves']} ({total['verbatim'] / max(1, total['halves']):.2f})")
    print(f"DISTINCT cells per part (episodes >= 2 bars): min {min(cells) if cells else '-'}, median "
          f"{statistics.median(cells) if cells else '-'}, share with >= 2: {sum(c >= 2 for c in cells) / max(1, len(cells)):.2f}")
    print(f"SEAM LEAPS > {JOIN}: {total['leaps']} of {total['seams']} seams")
    print(f"PEDAL (lowest part): inside a fifth mean {statistics.mean(fifth) if fifth else '-':.2f}; attacks per beat "
          f"median {statistics.median(per_beat):.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
