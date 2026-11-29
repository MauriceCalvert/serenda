# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""P2 (scarlatti_phrase_design.md S2.2, S5 risk 4, S6): which of Scarlatti's phrases RETURN earlier material, by
position in the piece -- the committed re-measurement of the design's scratch numbers. Read-only on scarlatti.db; all
69 sonatas; the reading is `analysis.phrase_returns`.

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_phrase_returns.py --db D:\\projects\\serenda\\corpus\\scarlatti.db

Printed, at each similarity threshold: the share of phrases NEW / returning the PREVIOUS phrase / returning an EARLIER
one, by third of the piece; for returns, the similarity and kept-points spread, whether the return keeps its source's
length in bars, its level shift and whether it sounds in another local key, the source's distance in phrases, and the
RHYME (a second-half phrase returning a first-half one, both in their half's last third). `--control` shuffles each
staff's levels within its movement first (the onsets and their times kept): the share of "returns" it still finds is
what chance alone matches at each threshold.
"""
from __future__ import annotations

import argparse
import dataclasses
import random
import sqlite3
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis.binary_journey import _double_bar_tick
from analysis.phrase_returns import phrases_of, sources
from scarlatti_chord_placement import _read

_MOVEMENTS = "SELECT ID FROM tMovement ORDER BY ID"
_MARKS = "SELECT at_tick, value FROM tScoreMark WHERE movement = ? AND kind = 'phrase' ORDER BY at_tick, seq"
_MEASURES = ("SELECT mc, at_tick, next FROM tScoreMeasure WHERE movement = ? AND part = "
             "(SELECT min(part) FROM tScoreMeasure WHERE movement = ?) ORDER BY mc")
_KEYS = "SELECT at_tick, key_pc, key_minor FROM tScoreChord WHERE movement = ? ORDER BY at_tick, seq"
_THRESHOLDS = (0.4, 0.5, 0.6)
_THIRDS = ("first", "middle", "last")


_CONTROL_SEED: int = 20261010


def _one(job: tuple[str, int, bool]) -> list[dict]:
    db, movement, control = job
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    found = _read(db, movement)
    if not found:
        return []
    if control:
        rng = random.Random(_CONTROL_SEED + movement)
        levels = {s: rng.sample([o.level for o in found if o.staff == s], sum(o.staff == s for o in found))
                  for s in {o.staff for o in found}}
        found = tuple(dataclasses.replace(o, level=levels[o.staff].pop()) for o in found)
    phrases = phrases_of(marks=conn.execute(_MARKS, (movement,)).fetchall(), found=found)
    split = _double_bar_tick([(int(m), int(t), n) for m, t, n in conn.execute(_MEASURES, (movement, movement))])
    keys = conn.execute(_KEYS, (movement,)).fetchall()
    key_at = lambda tick: next(((pc, mi) for t, pc, mi in reversed(keys) if t <= tick), None)  # noqa: E731
    last_bar = max(o.bar for o in found)
    rows = []
    for i, (ph, src) in enumerate(zip(phrases, sources(phrases=phrases, found=found))):
        half = 0 if split is None or ph.start < split else 1
        h_lo = 0 if half == 0 else split
        h_hi = split if half == 0 and split is not None else max(o.tick for o in found)
        row = {"third": min(2, 3 * (ph.bar0 - 1) // last_bar), "bars": ph.bar1 - ph.bar0 + 1, "half": half,
               "half_third": min(2, int(3 * (ph.start - h_lo) / max(1, h_hi - h_lo))), "sim": 0.0}
        if src is not None:
            s = phrases[src.source]
            row.update(sim=src.similarity, kept=src.kept, shift=src.shift, distance=i - src.source,
                       same_len=(s.bar1 - s.bar0) == (ph.bar1 - ph.bar0), key_change=key_at(s.start) != key_at(ph.start),
                       src_half=0 if split is None or s.start < split else 1,
                       src_half_third=min(2, int(3 * (s.start - 0) / max(1, (split or h_hi)))))
        rows.append(row)
    return rows


def _share(c: Counter) -> str:
    n = sum(c.values())
    return ", ".join(f"{k} {c[k] / n:.0%}" for k in ("new", "previous", "earlier")) + f" (n {n})"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--control", action="store_true")
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, int(m), args.control) for (m,) in conn.execute(_MOVEMENTS).fetchall()]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        rows = [r for rs in pool.map(_one, jobs) for r in rs]
    print(f"{len(rows)} phrases in {len(jobs)} movements\n")
    for th in _THRESHOLDS:
        kind = lambda r: "new" if r["sim"] < th else "previous" if r["distance"] == 1 else "earlier"  # noqa: E731
        print(f"THRESHOLD {th}: overall {_share(Counter(kind(r) for r in rows))}")
        for x in range(3):
            print(f"   piece's {_THIRDS[x]} third: {_share(Counter(kind(r) for r in rows if r['third'] == x))}")
        ret = [r for r in rows if kind(r) != "new"]
        print(f"   returns {len(ret)}: similarity median {np.median([r['sim'] for r in ret]):.2f}, kept median "
              f"{np.median([r['kept'] for r in ret]):.2f} [P10 {np.quantile([r['kept'] for r in ret], 0.1):.2f}, "
              f"P90 {np.quantile([r['kept'] for r in ret], 0.9):.2f}]")
        print(f"   same length in bars {sum(r['same_len'] for r in ret) / len(ret):.0%}; in another local key "
              f"{sum(r['key_change'] for r in ret) / len(ret):.0%}; level shift "
              + ", ".join(f"{k}: {v / len(ret):.0%}" for k, v in Counter(r['shift'] for r in ret).most_common(5)))
        print(f"   source distance (phrases) " + ", ".join(
            f"{k}: {v / len(ret):.0%}" for k, v in sorted(Counter(min(r['distance'], 6) for r in ret).items())))
        b_last = [r for r in rows if r["half"] == 1 and r["half_third"] == 2]
        rhyme = [r for r in b_last if kind(r) != "new" and r["src_half"] == 0]
        print(f"   RHYME: of {len(b_last)} phrases in the second half's last third, {len(rhyme) / len(b_last):.0%} "
              f"return a first-half phrase ({sum(r['src_half_third'] == 2 for r in rhyme)} of them its last third)\n")


if __name__ == "__main__":
    main()
