# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""W4-03: the STYLE SCORECARD -- our scarlatti pieces against Scarlatti's sonatas, measure by measure
(`analysis.style.style_metrics`, and the two-tune measures of `analysis.style.two_tune_measures`,
docs/Tier3_Design/scarlatti_two_tunes.md T1). Read-only on scarlatti.db; our pieces from their `.note` (and `.trace` for the
per-bar key).

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_style_scorecard.py --db D:\\projects\\serenda\\corpus\\scarlatti.db
        --ours output\\g3d2p [--ours <another folder> ...] [--workers 16]

Printed per measure: Scarlatti's 3/8 sonatas (median [P10, P90]), all 69, our pieces (median [P10, P90]) and a FLAG
-- `OUT` where our median lies outside Scarlatti's 3/8 P10-P90, `edge` outside his interquartile range -- then each of
our pieces' values beside the corpus band. The first look at which of our faults are real and how big.
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np

from analysis.pattern.pattern_points import onsets
from analysis.style.style_metrics import WHOLE, metrics
from analysis.style.two_tune_measures import two_tune_measures
from scarlatti_chord_placement import _MOVEMENTS, _read
from theory.harmony_scale import parse_key

_HARMONY = re.compile(r"^L2h Harmony bar (\d+) (\S+) ")


def _sonata(job: tuple) -> dict:
    db, movement, k, num, den = job
    found = _read(db, movement)
    return {"name": f"K{k}", "metre": f"{num}/{den}", **metrics(found, num=num, den=den),
            **two_tune_measures(found, num=num, den=den)}


def _ours(path: Path) -> dict:
    """One of our pieces: its `.note` rows as onsets (track 0 the upper staff), the per-bar key from its trace."""
    num, den = 3, 8
    bar_ticks: int = WHOLE * num // den
    keys: list[tuple[int, int, bool]] = []
    for line in path.with_suffix(".trace").read_text(encoding="utf-8").splitlines():
        m = _HARMONY.match(line)
        if m and (not keys or keys[-1][0] != (int(m.group(1)) - 1) * bar_ticks):
            pc, mode = parse_key(key=m.group(2))
            keys.append(((int(m.group(1)) - 1) * bar_ticks, pc, mode == "minor"))
    notes = []
    with path.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tick = int(round(Fraction(r["offset"]) * WHOLE))
            notes.append((int(r["track"]), tick, tick + int(round(Fraction(r["duration"]) * WHOLE)), int(r["midi"]),
                          int(r["bar"]), Fraction(r["beat"]).limit_denominator(96)))
    assert keys, f"{path}: no L2h Harmony lines in its trace -- compose it with tracing on"
    found = onsets(notes=notes, keys=keys)
    return {"name": path.stem, "metre": "3/8", **metrics(found, num=num, den=den),
            **two_tune_measures(found, num=num, den=den)}


def _band(xs: list[float]) -> tuple[float, float, float, float, float]:
    a = np.array(xs)
    return tuple(float(np.quantile(a, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--ours", action="append", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(k), int(n), int(d)) for m, k, n, d in conn.execute(_MOVEMENTS)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        corpus = list(pool.map(_sonata, jobs))
    ours = [_ours(p) for folder in args.ours for p in sorted(Path(folder).glob("*.note"))]
    names = [k for k in corpus[0] if k not in ("name", "metre")]
    three = [c for c in corpus if c["metre"] == "3/8"]
    print(f"Scarlatti: {len(corpus)} sonatas ({len(three)} in 3/8); ours: {len(ours)} pieces "
          f"({', '.join(o['name'] for o in ours)})\n")
    print(f"{'measure':26s} {'Scarlatti 3/8 median [P10, P90]':34s} {'all 69':>8s}   {'ours median [P10, P90]':30s} flag")
    for k in names:
        p10, q1, med, q3, p90 = _band([c[k] for c in three])
        all_med = _band([c[k] for c in corpus])[2]
        o10, _oq1, omed, _oq3, o90 = _band([o[k] for o in ours])
        flag = "OUT" if not p10 <= omed <= p90 else ("edge" if not q1 <= omed <= q3 else "")
        print(f"{k:26s} {med:8.3f} [{p10:7.3f}, {p90:7.3f}]          {all_med:8.3f}   {omed:8.3f} [{o10:7.3f}, "
              f"{o90:7.3f}]      {flag}")
    print("\nour pieces, measure by measure (* outside Scarlatti's 3/8 P10-P90):")
    for o in ours:
        cells = []
        for k in names:
            p10, _q1, _m, _q3, p90 = _band([c[k] for c in three])
            cells.append(f"{k}={o[k]:.3f}{'*' if not p10 <= o[k] <= p90 else ''}")
        print(f"  {o['name']}: " + "  ".join(cells))


if __name__ == "__main__":
    main()
