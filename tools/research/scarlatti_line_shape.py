# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""W4-04: the SHAPE of Scarlatti's upper line -- where each half and each phrase peaks, how wide it ranges, and how the
peak sits against the phrase's cadence. Read-only on scarlatti.db; all 69 sonatas; the line is the upper staff's top
note per onset (`analysis.pattern.pattern_points`); phrases are the experts' (`tScoreMark` `{` / `}` / `}{`), halves
split at the double bar (`analysis.binary_journey._double_bar_tick` on `tScoreMeasure`).

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_line_shape.py --db D:\\projects\\serenda\\corpus\\scarlatti.db

Printed: per half, where its highest note first sounds (0 = the half's start, 1 = its end) and its range; per phrase,
its length, range, the peak's position, and the bars from the peak to the phrase's last cadence mark; the share of
phrases whose peak lies in their first / middle / last third; and the leap rate (> 4 semitones) by phrase third.
"""
from __future__ import annotations

import argparse
import sqlite3
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis.binary_journey import _double_bar_tick
from scarlatti_chord_placement import _MOVEMENTS, _read
from analysis.pattern.pattern_points import UPPER

_MEASURES = "SELECT mc, at_tick, next FROM tScoreMeasure WHERE movement = ? AND part = (SELECT min(part) FROM tScoreMeasure WHERE movement = ?) ORDER BY mc"
_MARKS = "SELECT at_tick, kind, value FROM tScoreMark WHERE movement = ? ORDER BY at_tick, seq"
_LEAP: int = 4
_THIRDS = ("first", "middle", "last")


def _peak(pitches: list[int]) -> float:
    top = max(pitches)
    return next(i for i, p in enumerate(pitches) if p == top) / max(1, len(pitches) - 1)


def _one(job: tuple) -> dict:
    db, movement, k = job
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    line = [o for o in _read(db, movement) if o.staff == UPPER]
    ticks = np.array([o.tick for o in line])
    pitch = [o.line for o in line]
    split = _double_bar_tick([(int(m), int(t), n) for m, t, n in conn.execute(_MEASURES, (movement, movement))])
    halves = [(0, split), (split, None)] if split else [(0, None)]
    half_rows = []
    for lo, hi in halves:
        idx = [i for i, t in enumerate(ticks) if t >= lo and (hi is None or t < hi)]
        if len(idx) > 2:
            ps = [pitch[i] for i in idx]
            half_rows.append({"peak": _peak(ps), "range": max(ps) - min(ps)})
    marks = conn.execute(_MARKS, (movement,)).fetchall()
    opens = [t for t, kind, v in marks if kind == "phrase" and "{" in v]
    closes = [t for t, kind, v in marks if kind == "phrase" and "}" in v]
    cads = [t for t, kind, _v in marks if kind == "cadence"]
    phrases = []
    for start in opens:
        end = next((c for c in closes if c > start), None)
        if end is None:
            continue
        idx = [i for i, t in enumerate(ticks) if start <= t <= end]
        if len(idx) < 4:
            continue
        ps = [pitch[i] for i in idx]
        top_i = idx[int(np.argmax(ps))]
        cad = max((c for c in cads if start < c <= end), default=None)
        steps = [abs(b - a) > _LEAP for a, b in zip(ps, ps[1:])]
        third = [min(2, 3 * j // max(1, len(steps))) for j in range(len(steps))]
        phrases.append({"bars": line[idx[-1]].bar - line[idx[0]].bar + 1, "range": max(ps) - min(ps),
                        "peak": _peak(ps),
                        "peak_to_cadence_bars": None if cad is None else
                        line[int(np.searchsorted(ticks, cad, side="right")) - 1].bar - line[top_i].bar,
                        "leaps_by_third": [sum(s for s, t in zip(steps, third) if t == x) / max(1, third.count(x))
                                           for x in range(3)]})
    return {"K": k, "halves": half_rows, "phrases": phrases}


def _q(xs: list[float]) -> str:
    a = np.array(xs, dtype=float)
    return f"median {np.median(a):.2f} [P25 {np.quantile(a, 0.25):.2f}, P75 {np.quantile(a, 0.75):.2f}] (n {len(a)})"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(k)) for m, k, _n, _d in conn.execute(_MOVEMENTS)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = list(pool.map(_one, jobs))
    halves = [h for r in rows for h in r["halves"]]
    phrases = [p for r in rows for p in r["phrases"]]
    print(f"{len(rows)} sonatas, {len(halves)} halves, {len(phrases)} phrases\n")
    print(f"HALF: peak position {_q([h['peak'] for h in halves])}")
    print(f"      range (semitones) {_q([h['range'] for h in halves])}")
    first, second = [r["halves"][0] for r in rows if len(r["halves"]) == 2], [r["halves"][1] for r in rows if len(r["halves"]) == 2]
    print(f"      first half peak {_q([h['peak'] for h in first])}; second half {_q([h['peak'] for h in second])}")
    print(f"\nPHRASE: length (bars) {_q([p['bars'] for p in phrases])}")
    print(f"        range (semitones) {_q([p['range'] for p in phrases])}")
    print(f"        peak position {_q([p['peak'] for p in phrases])}")
    thirds = [min(2, int(p["peak"] * 3)) for p in phrases]
    print("        peak in the " + ", ".join(f"{_THIRDS[x]} third {thirds.count(x) / len(thirds):.1%}" for x in range(3)))
    gaps = [p["peak_to_cadence_bars"] for p in phrases if p["peak_to_cadence_bars"] is not None]
    print(f"        bars from the peak to the phrase's cadence {_q(gaps)}; peak AT the cadence bar "
          f"{sum(g == 0 for g in gaps) / len(gaps):.1%}, within 1 bar {sum(0 <= g <= 1 for g in gaps) / len(gaps):.1%}")
    by = np.array([p["leaps_by_third"] for p in phrases])
    print("        leap share (> 4 st) by phrase third: " + ", ".join(
        f"{_THIRDS[x]} {by[:, x].mean():.1%}" for x in range(3)))
    for lo, hi in ((1, 4), (5, 8), (9, 16), (17, 999)):
        sel = [p for p in phrases if lo <= p["bars"] <= hi]
        if sel:
            print(f"        phrases of {lo}-{hi if hi < 999 else '+'} bars: n {len(sel)}, range "
                  f"{np.median([p['range'] for p in sel]):.0f} st, peak position {np.median([p['peak'] for p in sel]):.2f}")


if __name__ == "__main__":
    main()
