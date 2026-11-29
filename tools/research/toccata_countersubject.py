# lawcheck: M008 an analysis/reporting CLI -- one measurement per fugue, printed as one table; cutting it at a
# statement count would scatter the grading away from the report it builds.

"""Is the countersubject KEPT against the middle entries? Bach's nine toccata fugues, outer lines only
(docs/Tier3_Design/toccata/toccata_implement.md S4c item 3; toccata_fragments.md S6.3 rule 3).

For every subject entry `toccata_keys._entries` finds (S6.2's subject cut, EXACT or VARIANT, outer lines), the OTHER
outer line is searched for the countersubject C (`toccata_variation._IDEAS`' cut): every window of C's length whose
tick span overlaps the entry's span by at least half the shorter of the two is scored on RHYTHM (share of equal
inter-onset values) and PITCH (share of equal signed step classes), the best kept and graded EXACT, VARIANT (rhythm at
least 0.85, pitch at least 0.6), RHYTHM (rhythm at least 0.85, pitch below 0.6) or FREE. An entry both outer lines
sound (a solo statement) has nothing against it and is left out. The EXPOSITION is the first V entries, V the fugue's
voice count (the 95th percentile of the notes sounding at an onset, at most 4); the rest are MIDDLE entries.

A fugue is LOCKED when C exactly or as a variant sounds against at least half its middle entries, else NOT KEPT
(`kept_policies`, which `tools/research/mine_toccata_ideas.py` writes into the composer's rules as `countersubject`).

    .venv\\Scripts\\python.exe tools\\research\\toccata_countersubject.py [--db ...]
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter
from fractions import Fraction
from pathlib import Path

from toccata_fragments import _GRAIN_PER_WHOLE, Entry, _notes, _step_class
from toccata_ideas import Template, _cut, _share
from toccata_keys import Section, _entries, _fugues, _read_lines
from toccata_t1_study import _DB
from toccata_variation import _IDEAS

_RHYTHM_MIN: float = 0.85
_PITCH_MIN: float = 0.6
_RANK: dict[str, int] = {"EXACT": 3, "VARIANT": 2, "RHYTHM": 1, "FREE": 0}
_KEPT: frozenset[str] = frozenset({"EXACT", "VARIANT"})
_MAX_VOICES: int = 4
_PERCENTILE: float = 0.95
_ONSET_SAMPLE: int = 7          # every 7th onset sampled for the voice count (a read, not a musical value)
LOCKED: str = "LOCKED"
NOT_KEPT: str = "NOT_KEPT"


def _grade(r: float, p: float) -> str:
    if r == 1.0 and p == 1.0:
        return "EXACT"
    if r >= _RHYTHM_MIN:
        return "VARIANT" if p >= _PITCH_MIN else "RHYTHM"
    return "FREE"


def _companion(t: Template, other: list[Entry], a: int, b: int, grain: Fraction) -> str:
    """The best grade of a C window in *other* overlapping the tick span [a, b)."""
    best: tuple = (-1, 0.0, 0.0)
    for s in range(len(other) - t.length + 1):
        w = other[s:s + t.length]
        c0, c1 = w[0].tick, (other[s + t.length].tick if s + t.length < len(other) else w[-1].tick + 1)
        if c1 <= a:
            continue
        if c0 >= b:
            break
        if min(b, c1) - max(a, c0) < 0.5 * min(b - a, c1 - c0):
            continue
        r = _share(t.rhythm, tuple(Fraction(y.tick - x.tick) / grain for x, y in zip(w, w[1:])))
        p = _share(t.classes, tuple(_step_class(y.pitch - x.pitch) for x, y in zip(w, w[1:])))
        best = max(best, (_RANK[_grade(r, p)], p, r))
    return next((g for g, k in _RANK.items() if k == best[0]), "FREE")


def _voices(db: sqlite3.Connection, s: Section, ppq: int) -> int:
    notes = _notes(db, s.movement, ppq)
    onsets = sorted({n.on for n in notes})[::_ONSET_SAMPLE]
    counts = sorted(sum(1 for n in notes if n.on <= o < n.off) for o in onsets)
    return min(_MAX_VOICES, counts[int(_PERCENTILE * (len(counts) - 1))])


def middle_grades(db: sqlite3.Connection, s: Section) -> Counter:
    """The grades of C against fugue *s*'s middle entries (module docstring)."""
    lines = _read_lines(db, s)
    by = {"TOP": lines.top, "BOTTOM": lines.bottom}
    grain = Fraction(lines.ppq * 4, _GRAIN_PER_WHOLE)
    _last, ideas = _IDEAS[f"{s.bwv}/{s.ordinal}"]
    _c, c_side, c0, c1 = next(i for i in ideas if i[0] == "C")
    _s, s_side, s0, s1 = next(i for i in ideas if i[0] == "S")
    t = _cut(by[c_side], lines.grid, start=c0, end=c1, ppq=lines.ppq, name="C", letter="C")
    subject = _cut(by[s_side], lines.grid, start=s0, end=s1, ppq=lines.ppq, name="S", letter="S")
    found = _entries(s, lines)
    out: Counter = Counter()
    for e in found[_voices(db, s, lines.ppq):]:
        if e.line == "BOTH":
            continue
        line = by[e.line]
        idx = next(k for k, x in enumerate(line) if x.tick == e.tick)
        end = line[min(idx + subject.length * e.times, len(line) - 1)].tick
        out[_companion(t, by["BOTTOM" if e.line == "TOP" else "TOP"], e.tick, end, grain)] += 1
    return out


def policy(grades: Counter) -> str:
    """LOCKED when C exactly or as a variant sounds against at least half the middle entries, else NOT_KEPT."""
    return LOCKED if 2 * sum(grades[g] for g in _KEPT) >= sum(grades.values()) else NOT_KEPT


def kept_policies(db: sqlite3.Connection) -> dict[str, str]:
    """Each fugue LOCKED or NOT_KEPT (module docstring), by `bwv/ordinal`."""
    return {f"{s.bwv}/{s.ordinal}": policy(middle_grades(db, s)) for s in _fugues(db)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=_DB)
    args = parser.parse_args()
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    print("| fugue | middle entries: EXACT / VARIANT / RHYTHM / FREE | policy |")
    print("|---|---|---|")
    for s in _fugues(db):
        g = middle_grades(db, s)
        print(f"| {s.bwv}/{s.ordinal} | {g['EXACT']} / {g['VARIANT']} / {g['RHYTHM']} / {g['FREE']} | {policy(g)} |")


if __name__ == "__main__":
    main()
