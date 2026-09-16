"""exb probe 4: why do bar-4/8-style verticals fault in the piece when the
same perm certifies clean? Isolate the surfaces and diff."""
from __future__ import annotations

from fractions import Fraction as F
from typing import List

from exb_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from gate import check
from pitch_model import surface_sorted, realize
from ops import seat_line

NAMES = ["S", "CS1", "CS2", "CS3"]


def show(tag: str, notes) -> None:
    faults = check(surface_sorted(notes), METRE, COMPASS)
    print(f"{tag}: {'CLEAN' if not faults else ''}")
    for f in faults:
        print("   ", f.show(METRE))


def cert_block(k: int, perm, ficta_line=None, ficta=None, reps=2) -> List:
    notes: List = []
    for v, nm in enumerate(perm):
        ln = LINES[nm].transposed(k) if k else LINES[nm]
        seat = seat_line(ln, KEY, BANDS[v], CENTERS[v])
        fc = ficta if ficta_line == nm else None
        print(f"    v{v} {nm}@{k:+d} seat {seat}")
        for rep in range(reps):
            notes += realize(ln, KEY, seat, v, rep * METRE.bar, f"r{rep}", ficta=fc)
    return notes


print("== T-2 perm CS3/CS1/CS2/S, 2 looped statements (the b8 config)")
show("cert", cert_block(-2, ["CS3", "CS1", "CS2", "S"]))

print("== T+4 perm CS3/CS2/CS1/S with ficta (the b4 config)")
show("cert", cert_block(4, ["CS3", "CS2", "CS1", "S"],
                        ficta_line="CS1", ficta={3: +1}))
