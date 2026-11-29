# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""P3 (scarlatti_phrase_design.md S2.3, S6): how each of Scarlatti's hands chords inside a phrase -- the committed
re-measurement of the design's scratch texture numbers. Read-only on scarlatti.db; all 69 sonatas; the reading is
`analysis.phrase_texture` over `analysis.phrase_returns`' phrases and sources.

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_phrase_texture.py --db D:\\projects\\serenda\\corpus\\scarlatti.db

Printed per hand: the share of NEW phrases that chord; of RETURNS, the share that chord when their source chorded and
when it did not; for chorded new phrases, where the first chord falls (opening / middle / approach) and the share of
bars from it to the phrase's end that chord (persistence).
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis.pattern.pattern_points import LOWER, UPPER
from analysis.phrase_returns import phrases_of, sources
from analysis.phrase_texture import STARTS, texture_rows
from scarlatti_chord_placement import _read

_MOVEMENTS = "SELECT ID FROM tMovement ORDER BY ID"
_MARKS = "SELECT at_tick, value FROM tScoreMark WHERE movement = ? AND kind = 'phrase' ORDER BY at_tick, seq"


def _one(job: tuple[str, int]) -> dict[int, list[dict]]:
    db, movement = job
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    found = _read(db, movement)
    if not found:
        return {UPPER: [], LOWER: []}
    phrases = phrases_of(marks=conn.execute(_MARKS, (movement,)).fetchall(), found=found)
    srcs = sources(phrases=phrases, found=found)
    return {s: texture_rows(phrases=phrases, sources=srcs, found=found, staff=s) for s in (UPPER, LOWER)}


def _rate(rows: list[dict]) -> str:
    return f"{sum(r['chorded'] for r in rows) / len(rows):.0%} (n {len(rows)})" if rows else "n 0"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, int(m)) for (m,) in conn.execute(_MOVEMENTS).fetchall()]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        parts = list(pool.map(_one, jobs))
    for staff, name in ((UPPER, "RIGHT hand"), (LOWER, "LEFT hand")):
        rows = [r for part in parts for r in part[staff]]
        new = [r for r in rows if not r["returns"]]
        ret = [r for r in rows if r["returns"]]
        print(f"{name}: {len(rows)} phrases")
        print(f"   NEW phrases chording {_rate(new)}")
        print(f"   RETURNS chording: source chorded {_rate([r for r in ret if r['source_chorded']])}, "
              f"source plain {_rate([r for r in ret if not r['source_chorded']])}")
        ch = [r for r in new if r["chorded"]]
        starts = Counter(r["start"] for r in ch)
        print("   new chorded phrases: first chord at " + ", ".join(
            f"{s} {starts[s] / len(ch):.0%}" for s in STARTS) + f"; persistence median "
              f"{np.median([r['persist'] for r in ch]):.2f} [P25 {np.quantile([r['persist'] for r in ch], .25):.2f}, "
              f"P75 {np.quantile([r['persist'] for r in ch], .75):.2f}], mean {np.mean([r['persist'] for r in ch]):.2f}")
        for s in STARTS:
            sel = [r["persist"] for r in ch if r["start"] == s]
            if sel:
                print(f"      starting at the {s}: persistence mean {np.mean(sel):.2f} (n {len(sel)})")


if __name__ == "__main__":
    main()
