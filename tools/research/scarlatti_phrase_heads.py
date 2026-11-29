# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""Several heads (scarlatti_phrase_design.md S5 risk 2): how the OPENING FIGURE of each of Scarlatti's phrases relates
to the earlier phrases' -- does a NEW phrase bring a new head, or derive one from an earlier head? Read-only on
scarlatti.db; all 69 sonatas; the reading is `analysis.phrase_heads` over `analysis.phrase_returns`' phrases.

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_phrase_heads.py --db D:\\projects\\serenda\\corpus\\scarlatti.db

Printed, per head length k (3, 4, 5 notes): for NEW and RETURN phrases (P2's 0.4 threshold), the share whose head
relates to an earlier phrase's head as `same` / `intervals` / `inverted` / `rhythm` / `contour` / `new`, the same
against the piece's FIRST phrase only, and the CONTROL: the same phrase's head against the earlier phrases of another
sonata in the same metre (what chance alone relates). Then the number of distinct heads per piece against its phrases.
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis.phrase_heads import HEAD_NOTES, RELATIONS, Head, head_of, head_table, strongest
from analysis.phrase_returns import MATERIAL_THRESHOLD, phrases_of, sources
from scarlatti_chord_placement import _read

_MOVEMENTS = "SELECT ID, time_num, time_den FROM tMovement ORDER BY ID"
_MARKS = "SELECT at_tick, value FROM tScoreMark WHERE movement = ? AND kind = 'phrase' ORDER BY at_tick, seq"
_LENGTHS: tuple[int, ...] = (3, HEAD_NOTES, 5)


def _heads(job: tuple[str, int]) -> dict:
    """One movement's phrases: each one's material (new / return) and its heads at every length."""
    db, movement = job
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    found = _read(db, movement)
    if not found:
        return {"movement": movement, "kinds": [], "heads": {k: [] for k in _LENGTHS}}
    phrases = phrases_of(marks=conn.execute(_MARKS, (movement,)).fetchall(), found=found)
    kinds = ["first" if s is None else "new" if s.similarity < MATERIAL_THRESHOLD else "return"
             for s in sources(phrases=phrases, found=found)]
    return {"movement": movement, "kinds": kinds,
            "heads": {k: [head_of(phrase=p, found=found, k=k) for p in phrases] for k in _LENGTHS}}


def _share(c: Counter) -> str:
    n = sum(c.values())
    return ", ".join(f"{r} {c[r] / n:.0%}" for r in RELATIONS) + f" (n {n})"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    movements = [(int(m), (int(n), int(d))) for m, n, d in conn.execute(_MOVEMENTS).fetchall()]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = {r["movement"]: r for r in pool.map(_heads, [(args.db, m) for m, _ in movements])}
    # The control partner: the next sonata in the same metre (cyclically), so its heads share the bar's rhythms.
    by_metre: dict[tuple[int, int], list[int]] = {}
    for m, metre in movements:
        by_metre.setdefault(metre, []).append(m)
    partner = {m: ms[(i + 1) % len(ms)] for ms in by_metre.values() for i, m in enumerate(ms) if len(ms) > 1}
    print(f"{sum(len(r['kinds']) for r in rows.values())} phrases in {len(rows)} movements; "
          f"control partners for {len(partner)}\n")
    for k in _LENGTHS:
        print(f"HEAD OF {k} NOTES")
        for kind in ("new", "return"):
            any_c, first_c, ctrl_c = Counter(), Counter(), Counter()
            for m, r in rows.items():
                heads: list[Head | None] = r["heads"][k]
                other: list[Head | None] = rows[partner[m]]["heads"][k] if m in partner else []
                for i, (kd, h) in enumerate(zip(r["kinds"], heads)):
                    if kd != kind or h is None:
                        continue
                    earlier = [e for e in heads[:i] if e is not None]
                    any_c[strongest(head=h, earlier=earlier)] += 1
                    if heads[0] is not None:
                        first_c[strongest(head=h, earlier=[heads[0]])] += 1
                    ctrl = [e for e in other[:i] if e is not None]
                    if ctrl:
                        ctrl_c[strongest(head=h, earlier=ctrl)] += 1
            print(f"   {kind.upper():6} vs any earlier: {_share(any_c)}")
            print(f"   {'':6} vs the first:   {_share(first_c)}")
            print(f"   {'':6} CONTROL:        {_share(ctrl_c)}")
        distinct = [(len({h for h in r["heads"][k] if h is not None}), sum(h is not None for h in r["heads"][k]))
                    for r in rows.values() if any(h is not None for h in r["heads"][k])]
        d, n = np.array([x for x, _ in distinct]), np.array([y for _, y in distinct])
        print(f"   distinct heads per piece median {np.median(d):.0f} [P25 {np.quantile(d, .25):.0f}, P75 "
              f"{np.quantile(d, .75):.0f}] of phrases median {np.median(n):.0f}; distinct/phrases median "
              f"{np.median(d / n):.2f}\n")
    for k in _LENGTHS:
        heads = [h for r in rows.values() for h in r["heads"][k] if h is not None]
        ups = np.array([max(0, *np.cumsum(h.intervals)) for h in heads])
        downs = np.array([-min(0, *np.cumsum(h.intervals)) for h in heads])
        print(f"REACH k {k} ({len(heads)} heads, steps): up median {np.median(ups):.0f} P90 {np.quantile(ups, .9):.0f} "
              f"P95 {np.quantile(ups, .95):.0f} max {ups.max()}; down median {np.median(downs):.0f} P95 "
              f"{np.quantile(downs, .95):.0f}; an interval of 7+ steps {np.mean([max(map(abs, h.intervals)) >= 7 for h in heads]):.1%}"
              f", of 5+ {np.mean([max(map(abs, h.intervals)) >= 5 for h in heads]):.1%}; a repeated note "
              f"{np.mean([0 in h.intervals for h in heads]):.1%} (of the intervals "
              f"{np.mean([i == 0 for h in heads for i in h.intervals]):.1%}), every interval one "
              f"{np.mean([not any(h.intervals) for h in heads]):.1%}")
    print(f"THE TABLE (k {HEAD_NOTES}): {head_table([(r['kinds'], r['heads'][HEAD_NOTES]) for r in rows.values()])}")


if __name__ == "__main__":
    main()
