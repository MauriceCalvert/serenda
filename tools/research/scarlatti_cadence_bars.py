# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as one report
"""How Scarlatti's INTERIOR cadences sound in 3/8 -- the arrival bar and the bar before, per hand (P1's gesture, the
operator 2026-10-11: "they all have unusual cadences"). Read-only on scarlatti.db; the 3/8 sonatas; the cadences are
the experts' marks (`tScoreMark` kind `cadence`, every one but each half's last), the onsets
`analysis.pattern.pattern_points` (a line pitch's scale level in the local key: degree = level mod 7 + 1).

    .venv\\Scripts\\python.exe tools\\research\\scarlatti_cadence_bars.py --db D:\\projects\\serenda\\corpus\\scarlatti.db

Printed per type (PAC / IAC / HC): where in the bar the mark falls; the commonest ARRIVAL bars -- each hand's onsets
as (offset in 16ths, degree), a held bar, and whether the hand is silent after its last onset; and the bass of the bar
BEFORE (its degrees in order).
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter

from analysis.binary_journey import _double_bar_tick
from analysis.pattern.pattern_points import LOWER, UPPER
from scarlatti_chord_placement import _MOVEMENTS, _read

_MARKS = "SELECT at_tick, value FROM tScoreMark WHERE movement = ? AND kind = 'cadence' ORDER BY at_tick, seq"
_MEASURES = ("SELECT mc, at_tick, next FROM tScoreMeasure WHERE movement = ? AND part = "
             "(SELECT min(part) FROM tScoreMeasure WHERE movement = ?) ORDER BY mc")
_SIXTEENTH: int = 360          # ticks (ppq 1440)


def _bar_shape(found, bar: int, staff: int, bar_start: int, bar_end: int) -> str:
    ons = [o for o in found if o.staff == staff and o.bar == bar]
    if not ons:
        return "-"
    last = max(ons, key=lambda o: o.tick)
    silent = max(last.releases) < bar_end - _SIXTEEN_TOL
    body = " ".join(f"{(o.tick - bar_start) // _SIXTEENTH}:{o.level % 7 + 1}" for o in sorted(ons, key=lambda o: o.tick))
    return body + (" |rest" if silent else "")


_SIXTEEN_TOL: int = 90


def _one(job: tuple) -> list[tuple[str, str, str, str, str]]:
    db, movement, num, den = job
    if (num, den) != (3, 8):
        return []
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    found = _read(db, movement)
    measures = [(int(m), int(t), n) for m, t, n in conn.execute(_MEASURES, (movement, movement))]
    split = _double_bar_tick(measures)
    marks = conn.execute(_MARKS, (movement,)).fetchall()
    halves = [[m for m in marks if split is None or m[0] < split], [m for m in marks if split is not None and m[0] >= split]]
    starts = sorted({t for _m, t, _n in measures})
    out = []
    for half in halves:
        for tick, kind in half[:-1]:
            ons = [o for o in found if o.tick <= tick]
            if not ons:
                continue
            bar = max(ons, key=lambda o: o.tick).bar
            bar_ons = [o.tick for o in found if o.bar == bar]
            b0 = min(bar_ons)
            nxt = [s for s in starts if s > b0]
            b1 = nxt[0] if nxt else b0 + 3 * 2 * _SIXTEENTH
            where = f"{(tick - b0) // _SIXTEENTH}/16"
            before = [o for o in found if o.staff == LOWER and o.bar == bar - 1]
            out.append((kind, where, _bar_shape(found, bar, UPPER, b0, b1), _bar_shape(found, bar, LOWER, b0, b1),
                        " ".join(str(o.level % 7 + 1) for o in sorted(before, key=lambda o: o.tick))))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", required=True)
    ap.add_argument("--top", type=int, default=12)
    args = ap.parse_args()
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    rows = [r for m, k, n, d in conn.execute(_MOVEMENTS).fetchall() for r in _one((args.db, m, n, d))]
    for kind in ("PAC", "IAC", "HC"):
        sel = [r for r in rows if r[0] == kind]
        print(f"\n== {kind}: {len(sel)} interior cadences in 3/8; mark at " + ", ".join(
            f"{w} {n}" for w, n in Counter(r[1] for r in sel).most_common(4)))
        print("  upper arrival bars: " + "; ".join(f"[{s}] x{n}" for s, n in Counter(r[2] for r in sel).most_common(args.top)))
        print("  lower arrival bars: " + "; ".join(f"[{s}] x{n}" for s, n in Counter(r[3] for r in sel).most_common(args.top)))
        print("  bass of the bar before: " + "; ".join(f"[{s}] x{n}" for s, n in Counter(r[4] for r in sel).most_common(8)))
        up_rest = sum(r[2].endswith("|rest") for r in sel) / max(1, len(sel))
        lo_rest = sum(r[3].endswith("|rest") for r in sel) / max(1, len(sel))
        held = sum(len(r[2].split()) == 1 for r in sel) / max(1, len(sel))
        print(f"  upper silent before the bar's end {up_rest:.0%}, lower {lo_rest:.0%}; upper one note in the bar {held:.0%}")


if __name__ == "__main__":
    main()
