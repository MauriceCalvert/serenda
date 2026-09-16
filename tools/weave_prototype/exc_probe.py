"""Probe: +4 answer fault detail; episode model with third-below anchor."""
from __future__ import annotations

from fractions import Fraction as F

from exc_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from exc_tables import show, slice_line
from pitch_model import surface_sorted, realize
from ops import seat_line


def t4_detail() -> None:
    print("== trio @+4 fault detail")
    lines = {nm: LINES[nm].transposed(4) for nm in LINES}
    notes = []
    for rep in range(2):
        for voice, nm in enumerate(["S", "CS1", "CS2"]):
            seat = seat_line(lines[nm], KEY, BANDS[voice], CENTERS[voice])
            notes += realize(lines[nm], KEY, seat, voice, rep * METRE.bar, f"t{rep}")
    show("trio@+4", notes, COMPASS)


def model3() -> None:
    print("== episode model: S[0:4] + CS1[0:4] uppers, anchor a 3rd below root")
    SH = slice_line(LINES["S"], 0, 4)
    CH = slice_line(LINES["CS1"], 0, 4)
    BH = slice_line(LINES["CS2"], 0, 1)
    s0 = seat_line(SH, KEY, BANDS[0], CENTERS[0])
    m0 = seat_line(CH, KEY, BANDS[1], CENTERS[1])
    b0 = seat_line(BH, KEY, BANDS[2], CENTERS[2])
    for tag, direction in (("desc", -1), ("asc", +1)):
        notes = []
        t = F(0)
        for c in range(3):
            k = direction * c
            notes += realize(SH.transposed(k), KEY, s0 + k, 0, t, f"c{c}h")
            notes += realize(CH.transposed(k), KEY, m0 + k, 1, t, f"c{c}m")
            notes += realize(BH.transposed(k - 2), KEY, b0 + k - 2, 2, t, f"c{c}b")
            t += F(3, 8)
        show(tag, notes, COMPASS)
    print("== exchanged variant (uppers swapped, same anchor)")
    for tag, direction in (("desc-x", -1), ("asc-x", +1)):
        notes = []
        t = F(0)
        for c in range(3):
            k = direction * c
            notes += realize(CH.transposed(k), KEY, m0 + 7 + k, 0, t, f"c{c}h")
            notes += realize(SH.transposed(k), KEY, s0 - 7 + k, 1, t, f"c{c}m")
            notes += realize(BH.transposed(k - 2), KEY, b0 + k - 2, 2, t, f"c{c}b")
            t += F(3, 8)
        show(tag, notes, COMPASS)


if __name__ == "__main__":
    t4_detail()
    model3()
