# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""W4-02's scorecard: how well do the placement findings PREDICT Scarlatti's chords, on sonatas the model never saw?
Read-only on scarlatti.db; every sonata, every onset (upper-staff onsets with the lower staff silent excluded, as in
Part B: not one hand's chord).

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_chord_predict.py --db D:\\projects\\serenda\\corpus\\scarlatti.db
        [--folds 5] [--ridge 1.0] [--workers 16]

Per onset: its context (`tools/research/scarlatti_chord_context.py`'s `_one`: Part A's partner and the 26 features). Nested
logistic models (ridge, one-hot features), fitted per population -- staff x previous onset single (ENTERING) or chord
(STAYING) -- on 4/5 of the SONATAS and scored on the held-out fifth, rotated so every onset is scored exactly once by
a model that never saw its sonata:
  M0 base rate;  M1 + persistence (`prev_bar`, `this_bar`);  M2 + material (`partner`);  M3 + every context feature.
(The previous onset is the population split, so M0 already knows it.) Printed: AUC (the chance a real chord outranks a
non-chord), log-loss and Brier score against M0, calibration by predicted decile, and for ENTERING onsets (where a
passage may start) the precision and recall of placing chords at the top-scored share equal to the real start rate.
"""
from __future__ import annotations

import argparse
import sqlite3
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from analysis.pattern.pattern_outcome import LEAP_HIDDEN, leap_outcome
from analysis.pattern.pattern_points import UPPER
from scarlatti_chord_context import _one
from scarlatti_chord_placement import _MOVEMENTS

_PERSIST = ("prev_bar", "this_bar")
_MATERIAL = ("partner",)
_OUT = ("prev",)                      # the population split, never a feature
_FOLD_SEED = 20261010
_IRLS_STEPS = 25
_EPS = 1e-9


def _design(rows: list[dict[str, str]], features: tuple[str, ...]) -> tuple[np.ndarray, list[tuple[str, str]]]:
    keys = sorted({(f, r[f]) for r in rows for f in features})
    col = {k: j for j, k in enumerate(keys)}
    x = np.zeros((len(rows), len(keys) + 1))
    x[:, -1] = 1.0
    for i, r in enumerate(rows):
        for f in features:
            x[i, col[(f, r[f])]] = 1.0
    return x, keys


def _fit(x: np.ndarray, y: np.ndarray, ridge: float) -> np.ndarray:
    """Ridge logistic regression by iteratively reweighted least squares (the intercept unpenalised)."""
    w = np.zeros(x.shape[1])
    pen = np.full(x.shape[1], ridge)
    pen[-1] = 0.0
    for _s in range(_IRLS_STEPS):
        p = 1 / (1 + np.exp(-(x @ w)))
        g = x.T @ (y - p) - pen * w
        h = (x * (p * (1 - p))[:, None]).T @ x + np.diag(pen) + _EPS * np.eye(x.shape[1])
        step = np.linalg.solve(h, g)
        w += step
        if np.abs(step).max() < 1e-6:
            break
    return w


def auc(y: np.ndarray, p: np.ndarray) -> float:
    """The Mann-Whitney AUC (ties at half)."""
    order = np.argsort(p, kind="mergesort")
    ranks = np.empty(len(p))
    sp = p[order]
    i = 0
    while i < len(sp):
        j = i
        while j + 1 < len(sp) and sp[j + 1] == sp[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    pos = int(y.sum())
    return float((ranks[y].sum() - pos * (pos + 1) / 2) / (pos * (len(y) - pos))) if 0 < pos < len(y) else float("nan")


def _scores(y: np.ndarray, p: np.ndarray) -> tuple[float, float, float]:
    q = np.clip(p, 1e-6, 1 - 1e-6)
    return auc(y, p), float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q))), float(np.mean((p - y) ** 2))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--ridge", type=float, default=1.0)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--outcome", choices=("chord", "leap"), default="chord")
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(k)) for m, k, _n, _d in conn.execute(_MOVEMENTS)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        per = list(pool.map(_one, jobs))
    rows = [r for p in per for r in p["rows"]]
    y = np.array([c for p in per for c in p["chord"]], dtype=bool)
    staff = np.array([s for p in per for s in p["staff"]])
    sonata = np.array([p["movement"] for p in per for _r in p["rows"]])
    safe = np.array([s != UPPER or r["other_now"] != "silent" for r, s in zip(rows, staff)])
    prev = np.array([r["prev"] == "True" for r in rows])
    if args.outcome == "leap":
        leap, before = leap_outcome(rows, list(staff), list(sonata))
        y, prev = np.array(leap, dtype=bool), np.array(before)
        rows = [{f: v for f, v in r.items() if f not in LEAP_HIDDEN} for r in rows]
        safe = np.ones(len(rows), dtype=bool)
    ids = np.unique(sonata)
    fold_of = dict(zip(np.random.default_rng(_FOLD_SEED).permutation(ids), np.arange(len(ids)) % args.folds))
    fold = np.array([fold_of[s] for s in sonata])
    context = tuple(f for f in rows[0] if f not in _PERSIST + _MATERIAL + _OUT)
    material = tuple(f for f in _MATERIAL if f in rows[0])
    models = {"M0 base": (), "M1 +persistence": _PERSIST, "M2 +material": _PERSIST + material,
              "M3 +context": _PERSIST + material + context}
    pred = {m: np.full(len(rows), np.nan) for m in models}
    for st in (0, 1):
        for pv in (False, True):
            pop = np.flatnonzero(safe & (staff == st) & (prev == pv))
            sub = [rows[i] for i in pop]
            for name, feats in models.items():
                x, _keys = _design(sub, feats) if feats else (np.ones((len(pop), 1)), [])
                for f in range(args.folds):
                    tr, te = fold[pop] != f, fold[pop] == f
                    if te.any():
                        w = _fit(x[tr], y[pop][tr].astype(float), args.ridge)
                        pred[name][pop[te]] = 1 / (1 + np.exp(-(x[te] @ w)))
    print(f"onsets scored {int(safe.sum())} (upper staff with the lower silent excluded: {int((~safe).sum())}); "
          f"chords {int(y[safe].sum())} ({y[safe].mean():.1%}); {args.folds} folds by sonata ({len(ids)} sonatas)")
    split = (("ENTERING (previous onset single: where a passage may start)", "STAYING (previous onset a chord)")
             if args.outcome == "chord" else ("after a STEP (previous step no leap)", "after a LEAP"))
    for label, mask in (("ALL onsets", safe), (split[0], safe & ~prev), (split[1], safe & prev)):
        for st, sname in ((None, "both staves"), (0, "upper"), (1, "lower")):
            m = mask if st is None else mask & (staff == st)
            print(f"\n{label} -- {sname}: n {int(m.sum())}, chords {int(y[m].sum())} ({y[m].mean():.1%})")
            base_ll = _scores(y[m], pred["M0 base"][m])[1]
            for name in models:
                a, ll, br = _scores(y[m], pred[name][m])
                print(f"  {name:16s} AUC {a:.3f}   log-loss {ll:.4f} ({(1 - ll / base_ll):+.1%} vs M0)   Brier {br:.4f}")
            if label == split[0]:
                rate = y[m].mean()
                for name in ("M2 +material", "M3 +context"):
                    score = pred[name][m]
                    k = max(1, int(round(rate * m.sum())))
                    top = np.argsort(-score)[:k]
                    hits = int(y[m][top].sum())
                    print(f"  {name}: chords at the top {k} scored onsets (the real start count): precision "
                          f"{hits / k:.1%}, recall {hits / y[m].sum():.1%}")
    print("\ncalibration, M3, all onsets (predicted decile: mean predicted -> observed chord rate, n):")
    p, yy = pred["M3 +context"][safe], y[safe]
    edges = np.quantile(p, np.linspace(0, 1, 11))
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (p >= lo) & (p <= hi)
        print(f"  [{lo:.3f}, {hi:.3f}]  {p[sel].mean():6.1%} -> {yy[sel].mean():6.1%}  (n {int(sel.sum())})")


if __name__ == "__main__":
    main()
