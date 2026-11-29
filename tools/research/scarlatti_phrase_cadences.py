# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""P1 (scarlatti_phrase_design.md S2.1, S6): where Scarlatti's cadences fall inside each half, of which type, in which
key -- the numbers the phrase plan draws its interior closes from. Read-only on scarlatti.db; all 69 sonatas; the
reading is `analysis.phrase_cadences.halves_of` (the miner's own, `tools/research/mine_binary_phrases.py`).

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_phrase_cadences.py --db D:\\projects\\serenda\\corpus\\scarlatti.db

Printed: cadences per half; the GAP between successive cadences (the half's start counts as the first boundary);
interior (every cadence but the half's last) types overall, by the half's third, by key (the home tonic / the medial
key / another) and by half; the half's last cadence type; the bars from the last interior to the half's end; and
how often two successive interiors share a type.
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter

import numpy as np

from analysis.phrase_cadences import THIRDS, Half, gaps, halves_of, third_of

_MOVEMENTS = "SELECT m.ID FROM tMovement m ORDER BY m.ID"


def _q(xs: list[float]) -> str:
    a = np.array(xs, dtype=float)
    return f"median {np.median(a):.1f} [P25 {np.quantile(a, 0.25):.1f}, P75 {np.quantile(a, 0.75):.1f}] (n {len(a)})"


def _share(c: Counter) -> str:
    n = sum(c.values())
    return ", ".join(f"{k} {v / n:.0%}" for k, v in c.most_common()) + f" (n {n})"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    halves: list[Half] = [h for (m,) in conn.execute(_MOVEMENTS).fetchall() for h in halves_of(conn=conn, movement=m)]
    print(f"{len(halves)} halves\n")
    print(f"cadences per half {_q([len(h.closes) for h in halves])}; half length {_q([h.bars for h in halves])}")
    print(f"bars per cadence (half length / cadences) {_q([h.bars / len(h.closes) for h in halves])}")
    g = gaps(halves)
    print(f"gap between successive cadences (bars) {_q(g)}")
    hist = Counter(min(x, 13) for x in g)
    print("   gap histogram: " + ", ".join(f"{x if x < 13 else '13+'}: {hist[x] / len(g):.0%}" for x in sorted(hist)))
    inter = [(h, c) for h in halves for c in h.closes[:-1]]
    print(f"\nINTERIOR cadences {len(inter)}: {_share(Counter(c.kind for _h, c in inter))}")
    for x in range(3):
        sel = Counter(c.kind for h, c in inter if third_of(bar=c.bar, half_bars=h.bars) == x)
        print(f"   in the half's {THIRDS[x]} third: {_share(sel)}")
    for key in ("home", "medial", "other"):
        print(f"   in the {key} key: {_share(Counter(c.kind for _h, c in inter if c.key == key))}")
    for half in (0, 1):
        print(f"   half {'AB'[half]}: {_share(Counter(c.kind for h, c in inter if h.index == half))}; keys "
              f"{_share(Counter(c.key for h, c in inter if h.index == half))}")
    print(f"\nLAST cadence of each half: A {_share(Counter(h.closes[-1].kind for h in halves if h.index == 0))}; "
          f"B {_share(Counter(h.closes[-1].kind for h in halves if h.index == 1))}")
    tail = [h.bars - h.closes[-2].bar for h in halves if len(h.closes) >= 2]
    print(f"bars from the last interior to the half's end {_q(tail)}")
    pairs = [(a.kind, b.kind) for h in halves for a, b in zip(h.closes[:-1], h.closes[1:-1])]
    print(f"successive interiors sharing a type {sum(a == b for a, b in pairs) / len(pairs):.0%} (n {len(pairs)})")


if __name__ == "__main__":
    main()
