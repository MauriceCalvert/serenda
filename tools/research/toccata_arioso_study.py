"""The ARIOSO's rulers (docs/Tier3_Design/toccata/toccata_implement.md S4f): over Bach's chordal ariosos (toccata.md
S6p.1 rule 4: 910/1 b19-40, 913/1 b15-32, 916/2 b1-21) or a span of one of OURS, per bar:

- the 32nd FIGURE: whether a part attacks twice within a 32nd (a written trill, turn, slide or run; Bach's 64ths
  included, ours stop at the 32nd by his ruling of 2026-10-07);
- the STRUCK beats: how many parts attack on beat 1 and on beat 3 (a part is Bach's actuator, our `.note` track).
- the TREADING-WATER rulers, one line a span (`tools/research/toccata_arioso_tread.py`, toccata.md S6t.1).

    .venv\\Scripts\\python.exe tools\\research\\toccata_arioso_study.py
    .venv\\Scripts\\python.exe tools\\research\\toccata_arioso_study.py --note <piece.note> --bars 12-27

Bach's are read off the MAIN checkout's `corpus/canonical.db` (`vNoteStrict`, ordered by onset). Exit 0 always: a
measurement.
"""

import argparse
import csv
import sqlite3
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from main_corpus import CANONICAL_DB
from toccata_arioso_tread import Attacks, tread

_DB: Path = CANONICAL_DB             # the main checkout's, from any worktree (tools/research/main_corpus.py)
# Bach's chordal ariosos on one sighing figure (toccata.md S6p.1 rule 4): (BWV, ordinal, first bar, last bar).
SPANS: tuple[tuple[str, int, int, int], ...] = (("910", 1, 19, 40), ("913", 1, 15, 32), ("916", 2, 1, 21))
_THIRTY_SECOND: Fraction = Fraction(1, 32)
_BEAT_THREE: Fraction = Fraction(1, 2)      # beat 3 of a 4/4 bar, in whole notes from the bar's start



def bach(db: sqlite3.Connection, bwv: str, ordinal: int, lo: int, hi: int) -> Attacks:
    """One of Bach's spans, its attacks (module docstring)."""
    row = db.execute("select ID, ppq from vMovement where catalog_number = ? and ordinal = ?", (bwv, ordinal)).fetchone()
    assert row is not None, f"BWV {bwv} has no preferred movement {ordinal}"
    mid, ppq = row
    notes = db.execute("select bar, onset_tick, actuator_ordinal, midiNote from vNoteStrict where movement = ? and bar between ? "
                       "and ? order by onset_tick", (mid, lo, hi)).fetchall()
    whole: int = 4 * ppq
    first: dict[int, int] = {}
    for b, t, _a, _p in notes:
        first[b] = min(first.get(b, t), t)
    return [(b, Fraction(t - first[b], whole), a, Fraction(t, whole), p) for b, t, a, p in notes]


def ours(path: Path, lo: int, hi: int) -> Attacks:
    """A span of one of our 4/4 `.note` files, its attacks (module docstring)."""
    with path.open(encoding="ascii") as f:
        rows = [r for r in csv.DictReader(f) if lo <= int(r["bar"]) <= hi]
    assert rows, f"{path}: no notes in bars {lo}-{hi}"
    return [(int(r["bar"]), Fraction(r["offset"]) - (int(r["bar"]) - 1), int(r["track"]), Fraction(r["offset"]),
             int(r["midi"]))
            for r in rows]


def measure(attacks: Attacks, lo: int, hi: int) -> tuple[list[int], list[int], list[int], list[int]]:
    """Per bar lo..hi: 1 where a part attacks twice within a 32nd, else 0; the parts attacking on beat 1; on beat 3;
    and the most NOTES attacked at one onset (the stack: a chord in one hand counts each of its notes)."""
    by_part: dict[int, list[tuple[Fraction, int]]] = defaultdict(list)
    for b, _o, a, at, _p in attacks:
        by_part[a].append((at, b))
    fast: set[int] = set()
    for line in by_part.values():
        onsets = sorted(set(line))
        fast.update(b for (t, b), (u, _c) in zip(onsets, onsets[1:]) if 0 < u - t <= _THIRTY_SECOND)
    one: dict[int, set[int]] = defaultdict(set)
    three: dict[int, set[int]] = defaultdict(set)
    stack: dict[tuple[int, Fraction], int] = defaultdict(int)
    for b, o, a, _at, _p in attacks:
        stack[(b, o)] += 1
        if o == 0:
            one[b].add(a)
        if o == _BEAT_THREE:
            three[b].add(a)
    widest: dict[int, int] = defaultdict(int)
    for (b, _o), k in stack.items():
        widest[b] = max(widest[b], k)
    bars = range(lo, hi + 1)
    return ([int(b in fast) for b in bars], [len(one[b]) for b in bars], [len(three[b]) for b in bars],
            [widest[b] for b in bars])


def report(name: str, attacks: Attacks, lo: int, hi: int) -> tuple[int, int]:
    """Print one span's rulers; its bars with a 32nd figure, and its bars."""
    fast, one, three, widest = measure(attacks, lo, hi)
    n: int = len(fast)
    print(f"{name} b{lo}-{hi}: 32nd figure in {sum(fast)}/{n} bars ({sum(fast) / n:.2f}); parts struck on beat 1 "
          f"mean {sum(one) / n:.2f}, beat 3 mean {sum(three) / n:.2f}; widest stack a bar "
          f"{' '.join(str(w) for w in widest)}")
    print(f"  32nd bars {''.join('x' if f else '.' for f in fast)}")
    print(tread(attacks, lo, hi))
    return sum(fast), n


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--note", type=Path, default=None, help="one of our 4/4 .note files")
    p.add_argument("--bars", default=None, help="lo-hi, the span of --note to read")
    p.add_argument("--span", action="append", default=[],
                   help="bwv,ordinal,lo,hi: one of Bach's spans read instead of the ariosos (repeatable)")
    a = p.parse_args()
    spans = tuple((w, int(o), int(lo), int(hi)) for w, o, lo, hi in (s.split(",") for s in a.span)) or SPANS
    if a.note is not None:
        assert a.bars, "--note needs --bars lo-hi (the arioso's bars)"
        lo, hi = (int(x) for x in a.bars.split("-"))
        report(a.note.name, ours(a.note, lo, hi), lo, hi)
        return 0
    db = sqlite3.connect(f"file:{_DB.as_posix()}?mode=ro", uri=True)
    totals = [report(f"BWV {w}/{o}", bach(db, w, o, lo, hi), lo, hi) for w, o, lo, hi in spans]
    fast, bars = sum(t[0] for t in totals), sum(t[1] for t in totals)
    print(f"pooled: 32nd figure in {fast}/{bars} bars ({fast / bars:.2f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
