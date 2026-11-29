# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""W4-01 Part B: what in the music decides where Scarlatti strikes a chord? (docs/Tier3_Design/scarlatti_grips/
studies/W4-01_placement_design.md.) Read-only on scarlatti.db; every sonata, every metre, every onset.

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_chord_context.py --db D:\\projects\\serenda\\corpus\\scarlatti.db
        [--new-only] [--min-support 40] [--min-sonatas 8] [--beam 200] [--margin 0.1] [--nulls 10] [--workers 16]

Per sonata (one process each): its onsets and Part A's partner for each (`tools/research/scarlatti_chord_placement.py`'s
seeds, theta 0.6), then each onset's context (`analysis.pattern.pattern_context`). Four populations -- staff (upper,
lower) x previous onset on the staff (single: ENTERING, chord: STAYING) -- each mined (`analysis.pattern.pattern_mine`)
in two folds (odd / even movement IDs trained, the other half held out). A rule is REPORTED when its training score
beats the best score mined on `--nulls` within-sonata shuffles of the outcome, and its held-out lift lies on the same
side of 1 with the held-out Wilson bound excluding the held-out base rate. `--new-only` drops the onsets whose most
similar earlier aligned onset was a chord (what the material already decided), leaving the new chording decisions;
`--fresh` keeps only FRESH starts (no chord earlier in the staff's bar or in its previous bar either). Upper-staff onsets count only where
the lower staff sounds (hand-safe: where it is silent the upper staff may hold both hands, W1-07); their chord rate with
the lower staff silent is printed apart. Rules found in both folds are merged; each list shows up to `--show` rules
that cover mostly different onsets (each new rule overlaps every shown one by at most `--overlap`, Jaccard).
"""
from __future__ import annotations

import argparse
import json
import sqlite3
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from analysis.pattern.pattern_agree import aligned, predictions
from analysis.pattern.pattern_context import Annotations, Chord, features
from analysis.pattern.pattern_outcome import LEAP_HIDDEN, leap_outcome
from analysis.pattern.pattern_mine import Rule, covering, matrix, measure, mine, wilson
from analysis.pattern.pattern_partial import occurrences
from analysis.pattern.pattern_points import LOWER, UPPER, points
from analysis.pattern.pattern_sia import cover, seeds, sia
from scarlatti_chord_placement import _MOVEMENTS, _read

_CHORDS = ("SELECT at_tick, key_pc, key_minor, root_pc, bass_pc, chord_type, label FROM tScoreChord "
           "WHERE movement = ? ORDER BY at_tick, seq")
_MARKS = "SELECT at_tick, kind, value FROM tScoreMark WHERE movement = ? ORDER BY at_tick, seq"
_METRE = "SELECT time_num, time_den, key FROM tMovement WHERE ID = ?"
_CHANGES = "SELECT at_tick, num, den FROM tMovementMetre WHERE movement = ? ORDER BY at_tick"
_FAR_BARS: int = 2                  # Part A's near / far line
_SEED_ARGS = {"min_size": 6, "gap": 2880, "cover_min": 0.02, "theta": 0.6}
_NULL_SEED = 20261010


def _annotations(conn: sqlite3.Connection, movement: int) -> Annotations:
    num, den, _key = conn.execute(_METRE, (movement,)).fetchone()
    marks = conn.execute(_MARKS, (movement,)).fetchall()
    chords = tuple(Chord(int(t), int(k), bool(mi), int(r), int(b), str(ct), str(lb))
                   for t, k, mi, r, b, ct, lb in conn.execute(_CHORDS, (movement,)))
    return Annotations(chords=chords,
                       cadences=tuple((int(t), str(v)) for t, kind, v in marks if kind == "cadence"),
                       phrases=tuple((int(t), str(v)) for t, kind, v in marks if kind == "phrase"),
                       metres=((0, int(num), int(den)),) + tuple((int(t), int(n), int(d))
                                                                 for t, n, d in conn.execute(_CHANGES, (movement,))),
                       home=(chords[0].key_pc, chords[0].minor))        # the experts' opening key


def _one(job: tuple) -> dict:
    db, movement, cat = job
    found = _read(db, movement)
    pts = points(found)
    chosen = cover(seeds(pts, sia(pts, min_size=_SEED_ARGS["min_size"], gap=_SEED_ARGS["gap"])), n=len(pts),
                   cover_min=_SEED_ARGS["cover_min"])
    occs = [o for k, s in enumerate(chosen)
            for o in occurrences(shape=np.array(s.shape), pts=pts, theta=_SEED_ARGS["theta"], seed=k)]
    pred = predictions(aligned(occs), found)
    partner = {b: (found[a].chord, abs(found[b].bar - found[a].bar) > _FAR_BARS) for b, a in pred.items()}
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rows = features(found=found, annotations=_annotations(conn, movement), partner=partner)
    return {"movement": movement, "K": cat, "rows": rows, "chord": [o.chord for o in found],
            "staff": [o.staff for o in found], "bar": [o.bar for o in found]}


def _report(name: str, rules: list[tuple[Rule, tuple, tuple, float]], examples: dict) -> None:
    print(f"\n=== {name}: {len(rules)} rules replicated (train fold -> held-out fold) ===")
    for up in (True, False):
        print(f"  {'RAISES' if up else 'LOWERS'} the chord rate:")
        for rule, (n, h, lift), (vn, vh, vlift), base in [r for r in rules if r[0].up == up][:25]:
            cond = " & ".join(f"{f}={v}" for f, v in rule.items)
            print(f"    {cond}\n        train n {n} chords {h / n:.1%} lift {lift:.2f} | held-out n {vn} chords "
                  f"{vh / max(1, vn):.1%} lift {vlift:.2f} | base {base:.1%} | sonatas {rule.sonatas} | e.g. "
                  f"{', '.join(examples[rule.items])}")


def _distinct(found: list, keys: list, x: np.ndarray, pop: np.ndarray, *, show: int, overlap: float) -> list:
    """One entry per rule (both folds merged: the fold with the weaker TRAINING lift kept), ranked by its training
    lift alone -- the held-out half is reported, never used to choose (W4-02 verification) -- then a greedy pick per
    direction of rules whose covered onsets overlap every picked one by <= *overlap*."""
    merged: dict = {}
    for entry in found:
        rule, train, held, base = entry
        weak = train[2]
        old = merged.get((rule.items, rule.up))
        if old is None or (weak < old[0] if rule.up else weak > old[0]):
            merged[(rule.items, rule.up)] = (weak, entry)
    out: list = []
    for up in (True, False):
        ranked = sorted((v for k, v in merged.items() if k[1] == up), key=lambda v: -v[0] if up else v[0])
        picked: list[np.ndarray] = []
        for _w, entry in ranked:
            cov = covering(entry[0], keys, x) & pop
            if all((cov & c).sum() / max(1, (cov | c).sum()) <= overlap for c in picked):
                picked.append(cov)
                out.append(entry)
            if len(picked) == show:
                break
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--new-only", action="store_true")
    ap.add_argument("--min-support", type=int, default=40)
    ap.add_argument("--min-sonatas", type=int, default=8)
    ap.add_argument("--beam", type=int, default=200)
    ap.add_argument("--margin", type=float, default=0.1)
    ap.add_argument("--nulls", type=int, default=10)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--outcome", choices=("chord", "leap"), default="chord",
                    help="leap (W4-04): the line reached by a leap; the split is the previous step's leap")
    ap.add_argument("--show", type=int, default=12)
    ap.add_argument("--overlap", type=float, default=0.5)
    ap.add_argument("--out", default="output/w4_context")
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(k)) for m, k, _n, _d in conn.execute(_MOVEMENTS)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        per = list(pool.map(_one, jobs))
    rows = [r for p in per for r in p["rows"]]
    y = np.array([c for p in per for c in p["chord"]])
    staff = np.array([s for p in per for s in p["staff"]])
    sonata = np.array([p["movement"] for p in per for _r in p["rows"]])
    where = [f"K{p['K']} b{b}" for p in per for b in p["bar"]]
    prev = np.array([r["prev"] == "True" for r in rows])
    if args.outcome == "leap":
        leap, before = leap_outcome(rows, list(staff), list(sonata))
        y, prev = np.array(leap), np.array(before)
        rows = [{f: v for f, v in r.items() if f not in LEAP_HIDDEN} for r in rows]
    keys, x = matrix(rows)
    keep = np.array([args.outcome == "leap" or (not args.new_only and not args.fresh
                                                or not r["partner"].startswith("chord"))
                     and (not args.fresh or (r["prev_bar"] == "False" and r["this_bar"] == "False"))
                     and (args.outcome == "leap" or s != UPPER or r["other_now"] != "silent")
                     for r, s in zip(rows, staff)])
    silent = (staff == UPPER) & np.array([r["other_now"] == "silent" for r in rows])
    print(f"upper-staff onsets with the lower staff silent: {int(silent.sum())}, chords {int((silent & y).sum())} "
          f"({(silent & y).sum() / max(1, silent.sum()):.1%}) -- excluded below (not hand-safe)")
    rng = np.random.default_rng(_NULL_SEED)
    out = Path(args.out + ("_leap" if args.outcome == "leap" else "_fresh" if args.fresh
                           else "_new" if args.new_only else ""))
    out.mkdir(parents=True, exist_ok=True)
    print(f"onsets {len(rows)}, chords {int(y.sum())} ({y.mean():.1%}); kept {int(keep.sum())}")
    saved: dict[str, list] = {}
    for st, st_name in ((UPPER, "upper"), (LOWER, "lower")):
        splits = ((False, "after a STEP (previous step no leap)"), (True, "after a LEAP")) if args.outcome == "leap" \
            else ((False, "ENTERING (previous onset single)"), (True, "STAYING (previous onset chord)"))
        for pv, pv_name in splits:
            pop = (staff == st) & (prev == pv) & keep
            replicated: list[tuple[Rule, tuple, tuple, float]] = []
            examples: dict = {}
            for fold in (1, 0):
                train, held = pop & (sonata % 2 == fold), pop & (sonata % 2 != fold)
                kw = dict(keys=keys, x=x, sonata=sonata, min_support=args.min_support, min_sonatas=args.min_sonatas // 2,
                          beam=args.beam, margin=args.margin)
                null_best = {True: 1.0, False: 1.0}
                for _t in range(args.nulls):
                    shuffled = y.copy()
                    for s in np.unique(sonata[train]):
                        idx = np.flatnonzero(train & (sonata == s))
                        shuffled[idx] = rng.permutation(shuffled[idx])
                    for r in mine(y=shuffled, mask=train, **kw):
                        null_best[r.up] = max(null_best[r.up], r.score)
                base_held = float(y[held].mean())
                for r in mine(y=y, mask=train, **kw):
                    if r.score <= null_best[r.up]:
                        continue
                    vn, vh, vlift = measure(r, keys, x, y, held)
                    lo, hi = wilson(vh, vn)
                    if vn and ((r.up and lo > base_held) or (not r.up and hi < base_held)):
                        replicated.append((r, measure(r, keys, x, y, train), (vn, vh, vlift), base_held))
                        cover_idx = np.flatnonzero(covering(r, keys, x) & (pop & y if r.up else pop & ~y))
                        examples[r.items] = [where[i] for i in cover_idx[:: max(1, len(cover_idx) // 3)][:3]]
            name = f"{st_name} staff, {pv_name}{' -- fresh starts only' if args.fresh else ' -- new chording only' if args.new_only else ''}"
            replicated = _distinct(replicated, keys, x, pop, show=args.show, overlap=args.overlap)
            _report(name, replicated, examples)
            saved[name] = [{"items": r.items, "up": r.up, "train": t, "held": v, "base_held": b, "sonatas": r.sonatas,
                            "examples": examples[r.items]} for r, t, v, b in replicated]
    (out / "rules.json").write_text(json.dumps(saved, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
