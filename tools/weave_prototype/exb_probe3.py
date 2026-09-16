"""exb probe 3: (i) per-level clean-perm enumeration (with recorded fictas);
(ii) sequence models with coherent STEPPED seats (seat_c = seat0 + dir*c)."""
from __future__ import annotations

from fractions import Fraction as F
from itertools import permutations
from typing import Dict, List, Optional, Tuple

from exb_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from exb_tables import _seat_or_none
from gate import check
from pitch_model import Line, surface_sorted, realize

NAMES = ["S", "CS1", "CS2", "CS3"]
FICTA: Dict[int, Tuple[str, Dict[int, int]]] = {
    4: ("CS1", {3: +1}),   # F -> F# (dominant answer)
    3: ("S", {2: -1}),     # B -> Bb (subdominant region)
}


def level_perms(k: int) -> List[str]:
    lines = {nm: (LINES[nm].transposed(k) if k else LINES[nm]) for nm in NAMES}
    fic = FICTA.get(k)
    clean: List[str] = []
    for perm in permutations(NAMES):
        notes: List = []
        bad = False
        for v, nm in enumerate(perm):
            seat = _seat_or_none(lines[nm], v)
            if seat is None:
                bad = True
                break
            fc = fic[1] if (fic and fic[0] == nm) else None
            for rep in range(2):
                notes += realize(lines[nm], KEY, seat, v, rep * METRE.bar, "c", ficta=fc)
        if bad:
            continue
        if not check(surface_sorted(notes), METRE, COMPASS):
            clean.append("/".join(perm))
    return clean


def stepped_sequences() -> None:
    print("== full-bar sequence models, coherent stepped seats, 3 copies")
    pairs = [("CS1", "CS3"), ("CS3", "CS1"), ("CS1", "CS2"), ("CS2", "CS1"),
             ("CS2", "CS3"), ("CS3", "CS2"), ("S", "CS3"), ("S", "CS2"),
             ("S", "CS1"), ("CS1", "S"), ("CS3", "S"), ("CS2", "S")]
    for tn, bn in pairs:
        for direction in (-1, +1):
            st0, sb0 = _seat_or_none(LINES[tn], 0), _seat_or_none(LINES[bn], 3)
            assert st0 is not None and sb0 is not None
            notes: List = []
            ok = True
            for cpy in range(3):
                k = direction * cpy
                top = LINES[tn].transposed(k) if k else LINES[tn]
                bot = LINES[bn].transposed(k) if k else LINES[bn]
                notes += realize(top, KEY, st0 + k, 0, cpy * METRE.bar, f"c{cpy}t")
                notes += realize(bot, KEY, sb0 + k, 3, cpy * METRE.bar, f"c{cpy}b")
            faults = check(surface_sorted(notes), METRE, {0: COMPASS[0], 3: COMPASS[3]})
            if not faults:
                print(f"  {tn} over {bn} dir {direction:+d}: CLEAN")


if __name__ == "__main__":
    for k in range(-3, 5):
        perms = level_perms(k)
        note = f" (+ficta {FICTA[k][0]}{FICTA[k][1]})" if k in FICTA else ""
        print(f"T{k:+d}{note}: {len(perms)}/24 perms clean")
        if 0 < len(perms) <= 12:
            for p in perms:
                print("   ", p)
    stepped_sequences()
