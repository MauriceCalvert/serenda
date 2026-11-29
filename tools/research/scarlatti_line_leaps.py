# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""P4 (scarlatti_phrase_design.md S2.4, S6): where Scarlatti's RIGHT hand leaps -- the rate the phrase plan's
arpeggiation draws from. Read-only on scarlatti.db; all 69 sonatas; the onset contexts are W4-03's
(`tools/research/scarlatti_chord_context.py`'s `_one`, `analysis.pattern.pattern_context`), a leap the line pitch reached by more
than a major third (`analysis.pattern.pattern_outcome`).

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_line_leaps.py --db D:\\projects\\serenda\\corpus\\scarlatti.db

Printed: the upper line's leap rate overall; on DOMINANT harmony (the chord on V or VII, or an applied chord) with the
line on a chord tone; on other harmony with the line on a chord tone; onto a non-chord tone; and on dominant harmony
after a leap and after a step (the broken chord's persistence).
"""
from __future__ import annotations

import argparse
import sqlite3
from concurrent.futures import ProcessPoolExecutor

from analysis.pattern.pattern_outcome import leap_outcome
from analysis.pattern.pattern_points import UPPER
from scarlatti_chord_context import _one
from scarlatti_chord_placement import _MOVEMENTS

_DOMINANT_DEGREES: frozenset[str] = frozenset({"V", "VII"})


def dominant(row: dict[str, str]) -> bool:
    """Whether an onset's harmony is dominant: its root on V or VII of the local key, or an applied chord."""
    return row["degree"] in _DOMINANT_DEGREES or row["applied"] == "True"


def leap_counts(per: list[dict]) -> dict[str, tuple[int, int]]:
    """(leaps, onsets) of the UPPER line by context (module docstring)."""
    rows = [r for p in per for r in p["rows"]]
    staff = [s for p in per for s in p["staff"]]
    sonata = [p["movement"] for p in per for _r in p["rows"]]
    leap, before = leap_outcome(rows, staff, sonata)
    sel = {"all": lambda r, b: True,
           "dominant_chord_tone": lambda r, b: dominant(r) and r["line_role"] != "other",
           "other_chord_tone": lambda r, b: not dominant(r) and r["line_role"] != "other",
           "non_chord_tone": lambda r, b: r["line_role"] == "other",
           "chord_tone_after_leap": lambda r, b: r["line_role"] != "other" and b,
           "chord_tone_after_step": lambda r, b: r["line_role"] != "other" and not b,
           "dominant_after_leap": lambda r, b: dominant(r) and r["line_role"] != "other" and b,
           "dominant_after_step": lambda r, b: dominant(r) and r["line_role"] != "other" and not b}
    out: dict[str, tuple[int, int]] = {}
    for name, f in sel.items():
        hits = [l for r, s, l, b in zip(rows, staff, leap, before) if s == UPPER and f(r, b)]
        out[name] = (sum(hits), len(hits))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    jobs = [(args.db, m, int(k)) for m, k, _n, _d in conn.execute(_MOVEMENTS)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        per = list(pool.map(_one, jobs))
    for name, (h, n) in leap_counts(per).items():
        print(f"upper line, {name}: leaps {h / n:.1%} (n {n})")


if __name__ == "__main__":
    main()
