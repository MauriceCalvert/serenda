"""exb probe 1: deterministic first-fit search for the B complex {CS1, CS2, CS3}.

Stage 1: enumerate small contour spaces in fixed order.
Stage 2: keep candidates whose 2-voice pair with S is gate-clean (both vertical
         orders, 2 looped statements).
Stage 3: cross-pair filter (CS1/CS2, CS1/CS3, CS2/CS3), memoized.
Stage 4: all 24 register permutations of {S,CS1,CS2,CS3} over 2 looped
         statements with band seats. First fully-clean tuple wins.
"""
from __future__ import annotations

from fractions import Fraction as F
from itertools import permutations, product
from typing import Dict, List, Tuple

from exb_data import BANDS, CENTERS, COMPASS, KEY, METRE, S
from gate import check
from pitch_model import Line, surface_sorted, realize
from ops import seat_line

EIGHTHS = (F(1, 8),) * 6
SYNC = (F(1, 8), F(1, 4), F(1, 4), F(1, 8))
QUARTERS = (F(1, 4),) * 3

_pair_cache: Dict[Tuple[Line, Line], bool] = {}
_seat_cache: Dict[Tuple[Line, int], int] = {}


def line_from(d0: int, ivs: Tuple[int, ...], durs: Tuple[F, ...], name: str) -> Line:
    degs, pls = [d0], [0]
    for iv in ivs:
        degs.append((degs[-1] - 1 + iv) % 7 + 1)
        pls.append(pls[-1] + iv)
    return Line(tuple(degs), tuple(durs), tuple(pls), name)


def seat_of(line: Line, voice: int) -> int:
    key = (line, voice)
    if key not in _seat_cache:
        _seat_cache[key] = seat_line(line, KEY, BANDS[voice], CENTERS[voice])
    return _seat_cache[key]


def pair_clean(x: Line, y: Line) -> bool:
    key = (x, y)
    if key in _pair_cache:
        return _pair_cache[key]
    ok = True
    for a, b in ((x, y), (y, x)):
        notes: List = []
        sa, sb = seat_of(a, 0), seat_of(b, 3)
        for rep in range(2):
            notes += realize(a, KEY, sa, 0, rep * METRE.bar, "h")
            notes += realize(b, KEY, sb, 3, rep * METRE.bar, "l")
        if check(surface_sorted(notes), METRE, {0: COMPASS[0], 3: COMPASS[3]}):
            ok = False
            break
    _pair_cache[key] = ok
    _pair_cache[(y, x)] = ok
    return ok


def perms_clean(lines: Dict[str, Line]) -> bool:
    names = ["S", "CS1", "CS2", "CS3"]
    for perm in permutations(names):
        notes: List = []
        for v, nm in enumerate(perm):
            seat = seat_line(lines[nm], KEY, BANDS[v], CENTERS[v])
            for rep in range(2):
                notes += realize(lines[nm], KEY, seat, v, rep * METRE.bar, "c")
        if check(surface_sorted(notes), METRE, COMPASS):
            return False
    return True


def main() -> None:
    cs1_all = [line_from(d0, ivs, EIGHTHS, "CS1")
               for d0 in (3, 1) for ivs in product((-1, 1), repeat=5)]
    cs2_all = [line_from(d0, ivs, SYNC, "CS2")
               for d0 in (3, 1) for ivs in product((-2, 2, -1, 1, -3, 3), repeat=3)]
    cs3_all = [line_from(d0, ivs, QUARTERS, "CS3")
               for d0 in (3, 1) for ivs in product((2, -2, 3, -3, 1, -1, 4, -4), repeat=2)]
    print(f"enumerated: CS1 {len(cs1_all)}  CS2 {len(cs2_all)}  CS3 {len(cs3_all)}")

    cs1s = [c for c in cs1_all if pair_clean(S, c)]
    cs2s = [c for c in cs2_all if pair_clean(S, c)]
    cs3s = [c for c in cs3_all if pair_clean(S, c)]
    print(f"S-pair survivors: CS1 {len(cs1s)}  CS2 {len(cs2s)}  CS3 {len(cs3s)}")

    tried = 0
    for a in cs1s:
        for b in cs2s:
            if not pair_clean(a, b):
                continue
            for c in cs3s:
                if not pair_clean(a, c) or not pair_clean(b, c):
                    continue
                tried += 1
                if perms_clean({"S": S, "CS1": a, "CS2": b, "CS3": c}):
                    print(f"WINNER after {tried} perm-stage candidates:")
                    for nm, ln in (("CS1", a), ("CS2", b), ("CS3", c)):
                        print(f"  {nm}: degrees {ln.degrees}  pls {ln.pls}")
                    return
    print(f"NO fully-clean tuple ({tried} tried at perm stage)")


if __name__ == "__main__":
    main()
