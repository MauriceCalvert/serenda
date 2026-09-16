"""Example C certified tables: deployed orbit, transposition levels, upper-pair
imitation, sequence model."""
from __future__ import annotations

from fractions import Fraction as F
from typing import List

from exc_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from gate import check
from pitch_model import Line, surface_sorted, realize
from ops import seat_line


def slice_line(line: Line, i0: int, i1: int) -> Line:
    return Line(line.degrees[i0:i1], line.durs[i0:i1], line.pls[i0:i1],
                f"{line.name}[{i0}:{i1}]")


def show(tag: str, notes, compass) -> bool:
    faults = check(surface_sorted(notes), METRE, compass)
    print(f"  {tag}: {'CLEAN' if not faults else ''}")
    for f in faults:
        print("     ", f.show(METRE))
    return not faults


def orbit() -> None:
    print("== deployed orbit (2 looped statements each)")
    S, CS1, CS2 = LINES["S"], LINES["CS1"], LINES["CS2"]
    combos = [
        ("S/CS1/CS2", [(0, S, None), (1, CS1, None), (2, CS2, None)]),
        ("CS1/S/CS2", [(0, CS1, None), (1, S, None), (2, CS2, None)]),
        ("S+CS2", [(0, S, None), (2, CS2, None)]),
        ("CS1+CS2", [(1, CS1, None), (2, CS2, None)]),
    ]
    for tag, assign in combos:
        notes = []
        for rep in range(2):
            for voice, line, _ in assign:
                seat = seat_line(line, KEY, BANDS[voice], CENTERS[voice])
                notes += realize(line, KEY, seat, voice, rep * METRE.bar, f"o{rep}")
        show(tag, notes, {v: COMPASS[v] for v, _l, _s in assign})


def transpositions() -> None:
    print("== whole-trio transposition levels (deployed perm S/CS1/CS2)")
    for k in range(-3, 5):
        lines = {nm: LINES[nm].transposed(k) for nm in LINES}
        try:
            assign = []
            for voice, nm in enumerate(["S", "CS1", "CS2"]):
                seat = seat_line(lines[nm], KEY, BANDS[voice], CENTERS[voice])
                assign.append((voice, lines[nm], seat))
        except AssertionError as e:  # lawcheck: L001 probe reports unseatable levels instead of dying
            print(f"  T{k:+d}: no seat")
            continue
        notes = []
        for rep in range(2):
            for voice, line, seat in assign:
                notes += realize(line, KEY, seat, voice, rep * METRE.bar, f"t{rep}")
        faults = check(surface_sorted(notes), METRE, COMPASS)
        kinds = sorted({f.kind for f in faults})
        print(f"  T{k:+d}: {'CLEAN' if not faults else f'{len(faults)} faults {kinds}'}")


def seq_model() -> None:
    print("== sequence model: S[0:4] head over CS2[0:1] anchor, 3 copies")
    SH = slice_line(LINES["S"], 0, 4)     # A C B A (3/8)
    BH = slice_line(LINES["CS2"], 0, 1)   # dotted-quarter anchor
    for tag, direction in (("desc", -1), ("asc", +1)):
        notes = []
        t = F(0)
        s0 = seat_line(SH, KEY, BANDS[0], CENTERS[0])
        b0 = seat_line(BH, KEY, BANDS[2], CENTERS[2])
        for c in range(3):
            k = direction * c
            notes += realize(SH.transposed(k), KEY, s0 + k, 0, t, f"c{c}h")
            notes += realize(BH.transposed(k), KEY, b0 + k, 2, t, f"c{c}b")
            t += F(3, 8)
        show(tag, notes, {0: COMPASS[0], 2: COMPASS[2]})


def imitation() -> None:
    print("== upper-pair petite stretto: S answered at 3/8 delay over held bass")
    S = LINES["S"]
    found = []
    for k in (0, 3, 4):
        for seat_b in range(20, 34):
            try:
                lead = realize(S, KEY, 33, 0, F(0), "lead")
                fol = realize(S.transposed(k), KEY, seat_b, 1, F(3, 8), "fol")
            except AssertionError:  # lawcheck: L001 residue-mismatched seats skipped in probe
                continue
            notes = lead + fol
            if not check(surface_sorted(notes), METRE, {0: COMPASS[0], 1: COMPASS[1]}):
                found.append((k, seat_b))
    for k, sb in found:
        print(f"  S vs S@{k:+d} delayed 3/8, follower seat {sb}")
    if not found:
        print("  NONE clean at 3/8 -> whole-bar answers only")


if __name__ == "__main__":
    orbit()
    transpositions()
    seq_model()
    imitation()
