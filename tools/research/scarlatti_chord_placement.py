# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""W4-01 Part A: does Scarlatti's chording follow his material? (docs/Tier3_Design/scarlatti_grips/studies/
W4-01_placement_design.md.) Read-only on scarlatti.db; every sonata, every metre, every note.

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_chord_placement.py --db D:\\projects\\serenda\\corpus\\scarlatti.db
        [--min-size 6] [--gap 2880] [--cover-min 0.02] [--theta 0.6] [--workers 16] [--control] [--only K]
        [--out output\\w4_placement]

Per sonata (one process each): its onsets (`analysis.pattern.pattern_points`), exact seeds by SIA / SIATEC and the
weighted cover (`pattern_sia`), each seed's fuzzy occurrences at similarity >= theta (`pattern_partial`), the aligned
onset pairs, their chord agreement against the closed-form null, and each onset's prediction from its most similar
earlier aligned partner (`pattern_agree`). `--control` shuffles each staff's levels first (material destroyed, chord
status kept): the patterns and pairs it still finds are chance. Writes `<out>/rows.json` (one record per sonata) and
prints the pooled report.
"""
from __future__ import annotations

import argparse
import json
import random
import sqlite3
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from math import sqrt
from pathlib import Path

import numpy as np

from analysis.pattern.pattern_agree import agreement, aligned, class_rates, predictions
from analysis.pattern.pattern_partial import occurrences
from analysis.pattern.pattern_points import LOWER, UPPER, Onset, onsets, points
from analysis.pattern.pattern_sia import cover, seeds, sia

_NOTES = ("SELECT n.actuator, n.onset_tick, n.release_tick, n.midiNote, n.bar, n.beat FROM tNote n "
          "JOIN tActuator a ON a.ID = n.actuator LEFT JOIN tNoteJunk j ON j.note = n.ID "
          "WHERE a.movement = ? AND j.note IS NULL")
_STAFF = "SELECT a.ID, avg(n.midiNote) FROM tActuator a JOIN tNote n ON n.actuator = a.ID WHERE a.movement = ? GROUP BY a.ID"
_KEYS = "SELECT at_tick, key_pc, key_minor FROM tScoreChord WHERE movement = ? ORDER BY at_tick, seq"
_MOVEMENTS = "SELECT m.ID, w.catalog_number, m.time_num, m.time_den FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work ORDER BY m.ID"
_SIM_BINS = (0.6, 0.8, 1.0)
_BAR_BINS = (2, 8)
_CONTROL_SEED = 20261010


def _read(db: str, movement: int) -> tuple[Onset, ...]:
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    means = dict(conn.execute(_STAFF, (movement,)).fetchall())
    upper = max(means, key=means.get)
    notes = [(UPPER if act == upper else LOWER, int(t), int(r), int(m), int(bar), Fraction(beat).limit_denominator(96))
             for act, t, r, m, bar, beat in conn.execute(_NOTES, (movement,))]
    keys = [(int(t), int(pc), bool(mi)) for t, pc, mi in conn.execute(_KEYS, (movement,))]
    return onsets(notes=notes, keys=keys)


def _bin(value: float, edges: tuple) -> int:
    return next((i for i, e in enumerate(edges) if value <= e), len(edges))


def _one(job: tuple) -> dict:
    db, movement, cat, args = job
    found = _read(db, movement)
    pts = points(found)
    if args.control:
        rng = random.Random(_CONTROL_SEED + movement)
        for staff in (UPPER, LOWER):
            idx = np.flatnonzero(pts[:, 1] == staff)
            pts[idx, 2] = rng.sample(list(pts[idx, 2]), len(idx))
    chosen = cover(seeds(pts, sia(pts, min_size=args.min_size, gap=args.gap)), n=len(pts), cover_min=args.cover_min)
    occs = [o for k, s in enumerate(chosen)
            for o in occurrences(shape=np.array(s.shape), pts=pts, theta=args.theta, seed=k)]
    pairs = aligned(occs)
    rates = class_rates(found)
    cells: Counter[str] = Counter()
    for p in pairs:
        a, b = found[p.a], found[p.b]
        key = f"sim{_bin(p.similarity, _SIM_BINS)}|bars{_bin(abs(b.bar - a.bar), _BAR_BINS)}|staff{a.staff}"
        cells[key + f"|{int(a.chord)}{int(b.chord)}"] += 1
        q = rates[(b.staff, b.beat)] if a.chord else 1 - rates[(b.staff, b.beat)]
        cells[key + "|expected"] += q
    pred = predictions(pairs, found)
    table: Counter[str] = Counter()
    for b, a in pred.items():
        on, before = found[b], found[a]
        prev = next((found[i] for i in range(b - 1, -1, -1) if found[i].staff == on.staff), None)
        far = abs(on.bar - before.bar) > _BAR_BINS[0]
        table[f"staff{on.staff}|far{int(far)}|prev{int(bool(prev and prev.chord))}|pred{int(before.chord)}"
              f"|chord{int(on.chord)}"] += 1
    starts: Counter[str] = Counter()
    last: dict[int, bool] = {}
    for i, on in enumerate(found):
        if on.chord and not last.get(on.staff, False):
            partner = pred.get(i)
            kind = "first" if partner is None else ("after_chord" if found[partner].chord else "after_single")
            far = partner is not None and abs(on.bar - found[partner].bar) > _BAR_BINS[0]
            lows = [o for o in found[:i] if o.staff == LOWER]
            safe = on.staff == LOWER or any(o.tick == on.tick for o in found if o.staff == LOWER) or bool(
                lows and max(lows[-1].releases) > on.tick)
            starts[f"staff{on.staff}|{kind}"] += 1
            starts[f"split|staff{on.staff}|{'far' if far else 'near'}|{'safe' if safe else 'silent'}|{kind}"] += 1
        last[on.staff] = on.chord
    hits, mean, var, n = agreement(pairs, found)
    return {"movement": movement, "K": cat, "onsets": len(found), "chords": sum(o.chord for o in found),
            "seeds": len(chosen), "occurrences": len(occs), "pairs": n, "agree": hits, "expected": mean,
            "variance": var, "predicted_onsets": len(pred), "cells": dict(cells), "table": dict(table),
            "starts": dict(starts)}


def _report(rows: list[dict]) -> None:
    tot = lambda k: sum(r[k] for r in rows)  # noqa: E731 -- a local sum
    print(f"sonatas {len(rows)}; onsets {tot('onsets')}, chord onsets {tot('chords')} "
          f"({tot('chords') / tot('onsets'):.1%}); seeds {tot('seeds')}, occurrences {tot('occurrences')}, "
          f"aligned pairs {tot('pairs')}; onsets with an earlier partner {tot('predicted_onsets')} "
          f"({tot('predicted_onsets') / tot('onsets'):.1%})")
    z = (tot("agree") - tot("expected")) / sqrt(tot("variance")) if tot("variance") else 0.0
    print(f"agreement {tot('agree')} / {tot('pairs')} = {tot('agree') / max(1, tot('pairs')):.1%}; null "
          f"{tot('expected') / max(1, tot('pairs')):.1%}; z {z:.1f}")
    cells: Counter[str] = Counter()
    table: Counter[str] = Counter()
    for r in rows:
        cells.update(r["cells"])
        table.update(r["table"])
    print("\nagreement by similarity bin x bar distance x staff (pairs, agree %, null %; chord-chord / chord-single):")
    for key in sorted({k.rsplit("|", 1)[0] for k in cells}):
        n = sum(cells[f"{key}|{x}"] for x in ("00", "01", "10", "11"))
        if n:
            agree = cells[f"{key}|00"] + cells[f"{key}|11"]
            print(f"  {key:22s} n {n:6d}  agree {agree / n:5.1%}  null {cells[key + '|expected'] / n:5.1%}  "
                  f"cc {cells[key + '|11']:5d}  cs+sc {cells[key + '|01'] + cells[key + '|10']:5d}")
    print("\nprediction from the most similar EARLIER aligned onset, split by this staff's PREVIOUS onset "
          "(entering = previous single, staying = previous chord):")
    for staff in (UPPER, LOWER):
        for far in (0, 1):
            for prev, what in ((0, "entering"), (1, "staying ")):
                def n(pred: int, chord: int | None) -> int:
                    return sum(v for k, v in table.items()
                               if k.startswith(f"staff{staff}|far{far}|prev{prev}|pred{pred}|")
                               and (chord is None or k.endswith(f"chord{chord}")))
                print(f"  staff {staff} {'far ' if far else 'near'} {what}  P(chord | partner chord) "
                      f"{n(1, 1) / max(1, n(1, None)):5.1%} (n {n(1, None):5d})   P(chord | partner single) "
                      f"{n(0, 1) / max(1, n(0, None)):5.1%} (n {n(0, None):5d})")


def _plain(row: dict) -> int:
    """The row's passage starts (the split keys count the same starts again)."""
    return sum(v for k, v in row["starts"].items() if not k.startswith("split"))


def _starts(rows: list[dict]) -> None:
    print("\nchord PASSAGE STARTS (a chord after a single onset on its staff), by the most similar earlier aligned "
          "partner: chorded / single / none (first statement of the material):")
    for staff in (UPPER, LOWER):
        got = {k: sum(r["starts"].get(f"staff{staff}|{k}", 0) for r in rows)
               for k in ("after_chord", "after_single", "first")}
        n = sum(got.values())
        print(f"  staff {staff}: {n} starts -- partner chorded {got['after_chord']} ({got['after_chord'] / n:.1%}), "
              f"partner single {got['after_single']} ({got['after_single'] / n:.1%}), first statement "
              f"{got['first']} ({got['first'] / n:.1%})")
    print("  split by partner distance and (upper staff) whether the lower staff sounds:")
    for staff in (UPPER, LOWER):
        for far in ("near", "far"):
            for safe in (("safe", "silent") if staff == UPPER else ("safe",)):
                got = {k: sum(r["starts"].get(f"split|staff{staff}|{far}|{safe}|{k}", 0) for r in rows)
                       for k in ("after_chord", "after_single")}
                n = sum(got.values())
                print(f"    staff {staff} {far:4s} {safe:6s}: {n:5d} starts with a partner, chorded "
                      f"{got['after_chord'] / max(1, n):.1%}")
    share = sorted((sum(r["starts"].get(f"staff{s}|after_chord", 0) for s in (UPPER, LOWER))
                    / max(1, _plain(r)), r["K"]) for r in rows if _plain(r) >= 5)
    print(f"  per sonata (>= 5 starts, n {len(share)}): share explained by a chorded partner, quartiles "
          f"{share[len(share) // 4][0]:.0%} / {share[len(share) // 2][0]:.0%} / {share[3 * len(share) // 4][0]:.0%}; "
          f"lowest {[(f'K{k}', f'{v:.0%}') for v, k in share[:4]]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--min-size", type=int, default=6)
    ap.add_argument("--gap", type=int, default=2880)
    ap.add_argument("--cover-min", type=float, default=0.02)
    ap.add_argument("--theta", type=float, default=0.6)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--control", action="store_true")
    ap.add_argument("--only", type=int, default=None, help="one K number")
    ap.add_argument("--out", default="output/w4_placement")
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(k), args) for m, k, _n, _d in conn.execute(_MOVEMENTS)
            if args.only is None or int(k) == args.only]
    with ProcessPoolExecutor(max_workers=min(args.workers, len(jobs))) as pool:
        rows = list(pool.map(_one, jobs))
    out = Path(args.out + ("_control" if args.control else ""))
    out.mkdir(parents=True, exist_ok=True)
    (out / "rows.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    _report(rows)
    _starts(rows)


if __name__ == "__main__":
    main()
