"""Probe: +4 answer faults, pair cleanliness, episode model M1 and its inversion."""
from __future__ import annotations

from fractions import Fraction as F
from typing import List, Tuple

from exa_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from gate import check
from pitch_model import Line, surface_sorted, realize
from ops import aligned_block, seat_line


def slice_line(line: Line, i0: int, i1: int) -> Line:
    return Line(line.degrees[i0:i1], line.durs[i0:i1], line.pls[i0:i1],
                f"{line.name}[{i0}:{i1}]")


def show(tag: str, notes, compass) -> None:
    faults = check(surface_sorted(notes), METRE, compass)
    print(f"  {tag}: {'CLEAN' if not faults else ''}")
    for f in faults:
        print("     ", f.show(METRE))


def t4_detail() -> None:
    print("== full trio @+4, home perm: fault detail")
    lines = {nm: LINES[nm].transposed(4) for nm in LINES}
    assign = []
    for voice, nm in enumerate(["S", "CS1", "CS2"]):
        assign.append((voice, lines[nm], seat_line(lines[nm], KEY, BANDS[voice], CENTERS[voice])))
    notes = []
    for rep in range(2):
        notes += aligned_block(assign, KEY, rep * METRE.bar, f"r{rep}")
    show("trio@+4", notes, COMPASS)


def pairs_at(k: int) -> None:
    print(f"== pairs @{k:+d} (upper/lower), two statements")
    for hi, lo in (("S", "CS1"), ("S", "CS2"), ("CS1", "CS2"),
                   ("CS1", "S"), ("CS2", "S"), ("CS2", "CS1")):
        lh, ll = LINES[hi].transposed(k), LINES[lo].transposed(k)
        sh = seat_line(lh, KEY, BANDS[0], CENTERS[0])
        sl = seat_line(ll, KEY, BANDS[2], CENTERS[2])
        notes = []
        for rep in range(2):
            notes += realize(lh, KEY, sh, 0, rep * METRE.bar, "h")
            notes += realize(ll, KEY, sl, 2, rep * METRE.bar, "l")
        show(f"{hi}/{lo}@{k:+d}", notes, {0: COMPASS[0], 2: COMPASS[2]})


def m1_probe() -> None:
    print("== episode model M1: S[3:8] over CS1[0:3], 3 desc copies + landing")
    hi, lo = slice_line(LINES["S"], 3, 8), slice_line(LINES["CS1"], 0, 3)
    for tag, top, bot, direction in (("M1", hi, lo, -1), ("M1inv", lo, hi, +1)):
        for octgap, sh_band, sl_band in ((0, BANDS[0], BANDS[2]),):
            notes = []
            t = F(0)
            for c in range(3):
                k = direction * c
                th, tb = top.transposed(k), bot.transposed(k)
                sh = seat_line(th, KEY, BANDS[0], CENTERS[0])
                sl = seat_line(tb, KEY, BANDS[2], CENTERS[2])
                notes += realize(th, KEY, sh, 0, t, f"c{c}h")
                notes += realize(tb, KEY, sl, 2, t, f"c{c}l")
                t += F(1, 2)
            show(tag, notes, {0: COMPASS[0], 2: COMPASS[2]})


if __name__ == "__main__":
    t4_detail()
    pairs_at(4)
    m1_probe()
