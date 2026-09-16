"""Certified tables for Example A: displacements, strettos, transposition levels."""
from __future__ import annotations

from fractions import Fraction as F
from itertools import permutations
from typing import Dict, List, Tuple

from exa_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from gate import check
from pitch_model import Line, surface_sorted, realize
from ops import aligned_block, seat_line


def transposition_levels() -> None:
    """Which whole-complex diatonic transpositions keep every line melodically
    legal and the aligned trio clean (home perm), over two statements."""
    print("== transposition levels (home perm S/CS1/CS2)")
    for k in range(-3, 5):
        lines = {nm: LINES[nm].transposed(k) for nm in LINES}
        try:
            assign = []
            for voice, nm in enumerate(["S", "CS1", "CS2"]):
                seat = seat_line(lines[nm], KEY, BANDS[voice], CENTERS[voice])
                assign.append((voice, lines[nm], seat))
        except AssertionError as e:  # lawcheck: L001 probe reports unseatable levels instead of dying
            print(f"  T{k:+d}: no seat ({e})")
            continue
        notes = []
        for rep in range(2):
            notes += aligned_block(assign, KEY, rep * METRE.bar, f"T{k}r{rep}")
        faults = check(surface_sorted(notes), METRE, COMPASS)
        kinds = sorted({f.kind for f in faults})
        print(f"  T{k:+d}: {'CLEAN' if not faults else f'{len(faults)} faults {kinds}'}")


def displacement_probe() -> None:
    """Single-voice shifts inside the aligned trio (dovetail candidates)."""
    print("== single-voice displacement of the aligned trio (2 statements)")
    deltas = [F(1, 16), F(1, 8), F(3, 16), F(1, 4)]
    names = ["S", "CS1", "CS2"]
    for perm in permutations(names):
        assign = []
        for voice, nm in enumerate(perm):
            seat = seat_line(LINES[nm], KEY, BANDS[voice], CENTERS[voice])
            assign.append((voice, LINES[nm], seat))
        clean: List[str] = []
        for voice, nm in enumerate(perm):
            for d in deltas:
                notes = []
                for rep in range(2):
                    notes += aligned_block(assign, KEY, rep * METRE.bar, "d",
                                           shifts={voice: d})
                notes = [n for n in notes if n.off <= 2 * METRE.bar]
                if not check(surface_sorted(notes), METRE, COMPASS):
                    clean.append(f"{nm}+{d}")
        print(f"  {'/'.join(perm):18s} clean shifts: {clean if clean else 'NONE'}")


def stretto_probe() -> None:
    """S against S: which (delta, diatonic offset, octave gap) overlaps are clean."""
    print("== stretto table: S vs S (leader v2 low, follower v0 high)")
    S = LINES["S"]
    found = []
    for k in (0, 1, 2, 3, 4):
        follower = S.transposed(k)
        for delta in (F(1, 4), F(1, 2), F(3, 4)):
            for seat_hi in range(28, 42):
                try:
                    lead = realize(S, KEY, 16, 2, F(0), "lead")
                    lead2 = realize(S, KEY, 16, 2, METRE.bar, "lead2")
                    fol = realize(follower, KEY, seat_hi, 0, delta, "fol")
                except AssertionError:
                    continue
                notes = lead + lead2 + fol
                span = [n for n in notes if n.on < METRE.bar + delta]
                if not check(surface_sorted(span), METRE,
                             {0: COMPASS[0], 2: COMPASS[2]}):
                    lo = min(n.sp.midi for n in fol)
                    found.append((k, str(delta), seat_hi, lo))
    for k, delta, seat, lo in found:
        print(f"  S vs S@{k:+d}, delta {delta}, follower seat {seat} (min midi {lo})")
    if not found:
        print("  NONE clean -> use head-fragment answers instead")


if __name__ == "__main__":
    transposition_levels()
    displacement_probe()
    stretto_probe()
