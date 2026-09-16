"""Calibration: the certified complex must pass the gate in home alignment,
in every register permutation, over two looped statements (seams exercised)."""
from __future__ import annotations

from fractions import Fraction as F
from itertools import permutations

from exa_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from gate import check
from pitch_model import surface_sorted
from ops import aligned_block, seat_line


def main() -> None:
    names = ["S", "CS1", "CS2"]
    total_bad = 0
    for perm in permutations(names):
        assign = []
        for voice, nm in enumerate(perm):
            seat = seat_line(LINES[nm], KEY, BANDS[voice], CENTERS[voice])
            assign.append((voice, LINES[nm], seat))
        notes = []
        for rep in range(2):
            notes += aligned_block(assign, KEY, rep * METRE.bar, f"cal{rep}")
        notes = surface_sorted(notes)
        faults = check(notes, METRE, COMPASS)
        tag = "CLEAN" if not faults else f"{len(faults)} faults"
        seats = {v: LINES[nm].name + "@" + str(s) for v, nm, s in
                 [(v, nm, seat) for (v, _l, seat), nm in zip(assign, perm)]}
        print(f"{'/'.join(perm):18s} {tag}   seats={seats}")
        for f in faults:
            print("   ", f.show(METRE))
        total_bad += len(faults)
    print("TOTAL FAULTS:", total_bad)


if __name__ == "__main__":
    main()
