"""exb probe 2: (i) fault detail + one-note ficta repair for T-2 and T+3;
(ii) ascending sequence-model search over half-bar slice cells."""
from __future__ import annotations

from fractions import Fraction as F
from typing import List, Optional

from exb_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from exb_tables import _home_block, _seat_or_none
from gate import check
from pitch_model import Line, surface_sorted, realize
from probe2 import slice_line

NAMES = ["S", "CS1", "CS2", "CS3"]


def show(tag: str, notes, compass) -> None:
    faults = check(surface_sorted(notes), METRE, compass)
    print(f"  {tag}: {'CLEAN' if not faults else ''}")
    for f in faults:
        print("     ", f.show(METRE))


def level_repairs() -> None:
    for k in (-2, 3):
        notes = _home_block(k)
        print(f"== T{k:+d} fault detail")
        for f in check(notes, METRE, COMPASS):
            print("   ", f.show(METRE))
        for nm in NAMES:
            done = False
            for idx in range(len(LINES[nm].degrees)):
                for alt in (+1, -1):
                    trial = _home_block(k, ficta_line=nm, ficta={idx: alt})
                    if trial is not None and not check(trial, METRE, COMPASS):
                        deg = LINES[nm].transposed(k).degrees[idx]
                        print(f"  T{k:+d} REPAIR: {nm} note {idx} alt {alt:+d} "
                              f"(degree {deg}) -> CLEAN")
                        done = True
                        break
                if done:
                    break
            if done:
                break


def asc_seq_search() -> None:
    """Half-bar (3/8) slice-cell pairs, 3 ascending copies at 3/8 spacing."""
    print("== ascending half-bar sequence search (copies every 3/8, step +1)")
    cells = {
        "S[0:2]": slice_line(LINES["S"], 0, 2),
        "CS1[0:3]": slice_line(LINES["CS1"], 0, 3),
        "CS1[3:6]": slice_line(LINES["CS1"], 3, 6),
        "CS2[0:2]": slice_line(LINES["CS2"], 0, 2),
        "CS2[2:4]": slice_line(LINES["CS2"], 2, 4),
    }
    for tn, top0 in cells.items():
        for bn, bot0 in cells.items():
            if tn == bn:
                continue
            notes: List = []
            bad = False
            for cpy in range(3):
                k = cpy
                top = top0.transposed(k) if k else top0
                bot = bot0.transposed(k) if k else bot0
                st, sb = _seat_or_none(top, 0), _seat_or_none(bot, 3)
                if st is None or sb is None:
                    bad = True
                    break
                t = cpy * F(3, 8)
                notes += realize(top, KEY, st, 0, t, f"c{cpy}t")
                notes += realize(bot, KEY, sb, 3, t, f"c{cpy}b")
            if bad:
                continue
            if not check(surface_sorted(notes), METRE, {0: COMPASS[0], 3: COMPASS[3]}):
                print(f"  {tn} over {bn}: CLEAN ascending")


def full_bar_asc_detail() -> None:
    print("== full-bar ascending fault detail")
    for tn, bn in (("CS1", "CS3"), ("CS3", "CS1"), ("S", "CS1"), ("S", "CS3")):
        notes: List = []
        bad = False
        for cpy in range(3):
            k = cpy
            top = LINES[tn].transposed(k) if k else LINES[tn]
            bot = LINES[bn].transposed(k) if k else LINES[bn]
            st, sb = _seat_or_none(top, 0), _seat_or_none(bot, 3)
            if st is None or sb is None:
                bad = True
                break
            notes += realize(top, KEY, st, 0, cpy * METRE.bar, f"c{cpy}t")
            notes += realize(bot, KEY, sb, 3, cpy * METRE.bar, f"c{cpy}b")
        if bad:
            continue
        show(f"{tn} over {bn} asc", notes, {0: COMPASS[0], 3: COMPASS[3]})


if __name__ == "__main__":
    level_repairs()
    full_bar_asc_detail()
    asc_seq_search()
