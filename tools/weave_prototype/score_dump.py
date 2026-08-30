"""Human-readable per-bar score dump of a surface JSON."""
from __future__ import annotations

import json
import sys
from fractions import Fraction


def main(path: str) -> None:
    with open(path) as fh:
        data = json.load(fh)
    notes = [(Fraction(on), Fraction(dur), name, midi, voice, prov)
             for on, dur, name, midi, voice, prov in data["notes"]]
    n_bars = int(max(on + dur for on, dur, *_ in notes)) + 0
    for b in range(n_bars):
        t0, t1 = Fraction(b), Fraction(b + 1)
        print(f"bar {b + 1}:")
        for v in range(3):
            ns = [(on, dur, name, prov) for on, dur, name, midi, voice, prov in notes
                  if voice == v and t0 <= on < t1]
            row = " ".join(f"{name}@{on - t0}x{dur}" for on, dur, name, _ in ns)
            src = {p.split("/")[0] for _, _, _, p in ns}
            print(f"  v{v}: {row if row else '(rest)'}   <{','.join(sorted(src))}>")


if __name__ == "__main__":
    main(sys.argv[1])
