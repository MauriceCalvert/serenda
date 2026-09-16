"""Example C: the trio realization. 16 bars, 6/8, A minor.

Asymmetric grammar: the two uppers trade the subject every bar (call-and-response)
and carry the rest grammar; the bass is the continuo floor (walking cells, almost
no rests, owns the cadences) and never bears the subject.
Itinerary: i -> VI -> (asc episode) -> III with its own cadence -> (asc episode)
-> V (ficta F#) -> i rounding -> iv -> V(4-3 sus, G#) -> i.
"""
from __future__ import annotations

import json
from fractions import Fraction as F
from typing import Dict, List, Optional

from exc_data import COMPASS, KEY, LINES, METRE
from exc_tables import slice_line
from gate import check
from mine import measure
from pitch_model import Line, Note, SP, surface_sorted, realize

S, CS1, CS2 = LINES["S"], LINES["CS1"], LINES["CS2"]
SH = slice_line(S, 0, 4)      # A C B A head (3/8)
CH = slice_line(CS1, 0, 4)    # C B C D head (3/8)
BH = slice_line(CS2, 0, 1)    # dotted-quarter anchor
BAR = METRE.bar
L = {c: i for i, c in enumerate("CDEFGAB")}


def stmt(voice: int, line: Line, k: int, seat: int, t0: F, prov: str,
         ficta: Optional[Dict[int, int]] = None,
         drop_head: int = 0, drop_tail: int = 0) -> List[Note]:
    tl = line.transposed(k) if k else line
    return realize(tl, KEY, seat, voice, t0, prov, ficta=ficta,
                   drop_head=drop_head, drop_tail=drop_tail)


def hold(voice: int, t0: F, dur: F, letter: int, octave: int, prov: str,
         alt: int = 0) -> Note:
    return Note(voice, t0, dur, SP(letter, alt, octave), prov)


def bt(b: int) -> F:
    return (b - 1) * BAR


def build() -> List[Note]:
    n: List[Note] = []
    FIC_S4 = {2: +1, 7: +1}   # S@+4: both 6^ notes raised (dominant-region ficta)
    # ---- i: call and response, bars 1-2 ---------------------------------
    n += stmt(0, S, 0, 33, bt(1), "b1/v0:S@0")
    n += stmt(2, CS2, 0, 19, bt(1), "b1/v2:CS2@0")
    n += stmt(1, S, 0, 26, bt(2), "b2/v1:S@0")
    n += stmt(0, CS1, 0, 35, bt(2), "b2/v0:CS1@0", drop_tail=1)   # breath
    n += stmt(2, CS2, 0, 19, bt(2), "b2/v2:CS2@0")
    # ---- VI: call and response, bars 3-4 --------------------------------
    n += stmt(0, S, -2, 31, bt(3), "b3/v0:S@-2")
    n += stmt(1, CS1, -2, 26, bt(3), "b3/v1:CS1@-2")
    n += stmt(2, CS2, -2, 17, bt(3), "b3/v2:CS2@-2")
    n += stmt(1, S, -2, 24, bt(4), "b4/v1:S@-2", drop_head=1, drop_tail=1)  # breaths
    n += stmt(0, CS1, -2, 33, bt(4), "b4/v0:CS1@-2")
    n += stmt(2, CS2, -2, 17, bt(4), "b4/v2:CS2@-2")
    # ---- episode 1 (bars 5-6): ascending, uppers EXCHANGE head-cells ----
    ep1 = [
        (0, SH, 0, 33), (1, CH, 0, 28), (2, BH, -2, 17),
        (0, CH, 1, 36), (1, SH, 1, 27), (2, BH, -1, 18),
        (0, SH, 2, 35), (1, CH, 2, 30), (2, BH, 0, 19),
    ]
    for c in range(3):
        t = bt(5) + c * F(3, 8)
        for voice, cell, k, seat in ep1[3 * c:3 * c + 3]:
            dt = 1 if (c == 2 and voice == 0) else 0
            n += stmt(voice, cell, k, seat, t,
                      f"ep1.c{c}/v{voice}:{cell.name}@{k}", drop_tail=dt)
    # cadence in C (second half of bar 6): 4-3 sus from the cell's own tone
    n.append(hold(0, bt(6) + F(1, 4), F(5, 16), L["C"], 5, "cadC/v0:S[0:4]@+2.n3 ext prep+sus4"))
    n.append(hold(0, bt(6) + F(9, 16), F(3, 16), L["B"], 4, "cadC/v0:res 3"))
    n.append(hold(1, bt(6) + F(3, 8), F(3, 8), L["D"], 4, "cadC/v1:CS1[3:4]@+1 held"))
    n.append(hold(2, bt(6) + F(3, 8), F(3, 8), L["G"], 2, "cadC/v2:clausula-bass 5^"))
    # ---- III: response and call, bars 7-8 (arrival elides: bass C = n0) --
    n += stmt(1, S, 2, 28, bt(7), "b7/v1:S@+2")
    n += stmt(0, CS1, 2, 37, bt(7), "b7/v0:CS1@+2", drop_tail=1)   # breath
    n += stmt(2, CS2, 2, 21, bt(7), "b7/v2:CS2@+2")
    n += stmt(0, S, 2, 35, bt(8), "b8/v0:S@+2")
    n += stmt(1, CS1, 2, 30, bt(8), "b8/v1:CS1@+2")
    n += stmt(2, CS2, 2, 21, bt(8), "b8/v2:CS2@+2")
    # ---- episode 2 (bars 9-10): ascending to the dominant ---------------
    ep2 = [
        (0, SH, 2, 35), (1, CH, 2, 30), (2, BH, 0, 19),
        (0, CH, 3, 38), (1, SH, 3, 29), (2, BH, 3, 22),
        (0, SH, 4, 37), (1, CH, 4, 32), (2, BH, 2, 21),
    ]
    for c in range(3):
        t = bt(9) + c * F(3, 8)
        for voice, cell, k, seat in ep2[3 * c:3 * c + 3]:
            n += stmt(voice, cell, k, seat, t, f"ep2.c{c}/v{voice}:{cell.name}@{k}")
    # dominant-prep tail (second half of bar 10): v0 breathes before its apex
    n.append(hold(1, bt(10) + F(3, 8), F(3, 8), L["G"], 4, "ep2.tail/v1:S[0:4]@+4.n2-step"))
    n.append(hold(2, bt(10) + F(3, 8), F(3, 8), L["B"], 2, "ep2.tail/v2:clausula 5^-of-V"))
    # ---- V: call and response with ficta, bars 11-12 (v0 apex B5) -------
    n += stmt(0, S, 4, 37, bt(11), "b11/v0:S@+4", ficta=FIC_S4)
    n += stmt(1, CS1, 4, 32, bt(11), "b11/v1:CS1@+4", ficta={1: +1}, drop_tail=1)
    n += stmt(2, CS2, 4, 23, bt(11), "b11/v2:CS2@+4")
    n += stmt(1, S, 4, 30, bt(12), "b12/v1:S@+4", ficta=FIC_S4, drop_tail=1)
    n += stmt(0, CS1, 4, 39, bt(12), "b12/v0:CS1@+4", ficta={1: +1}, drop_tail=1)
    n += stmt(2, CS2, 4, 23, bt(12), "b12/v2:CS2@+4")
    # ---- i rounding: call and response, bars 13-14 ----------------------
    n += stmt(0, S, 0, 33, bt(13), "b13/v0:S@0")
    n += stmt(1, CS1, 0, 28, bt(13), "b13/v1:CS1@0", drop_tail=1)  # breath
    n += stmt(2, CS2, 0, 19, bt(13), "b13/v2:CS2@0")
    n += stmt(1, S, 0, 26, bt(14), "b14/v1:S@0")
    n += stmt(0, CS1, 0, 35, bt(14), "b14/v0:CS1@0")
    n += stmt(2, CS2, 0, 19, bt(14), "b14/v2:CS2@0", drop_head=1)  # bass breath
    # ---- iv -> V(4-3, G# ficta) -> i, bars 15-16 ------------------------
    n.append(hold(2, bt(15), F(3, 8), L["D"], 2, "cadA/v2:clausula-bass 4^"))
    n.append(hold(2, bt(15) + F(3, 8), F(3, 8), L["E"], 2, "cadA/v2:clausula-bass 5^"))
    n.append(hold(0, bt(15), F(9, 16), L["A"], 4, "cadA/v0:S[6:8]-style prep+sus4"))
    n.append(hold(0, bt(15) + F(9, 16), F(3, 16), L["G"], 4, "cadA/v0:res 3 (ficta)", alt=+1))
    n.append(hold(1, bt(15), F(3, 8), L["D"], 4, "cadA/v1:tenor 4^"))
    n.append(hold(1, bt(15) + F(3, 8), F(3, 8), L["B"], 3, "cadA/v1:tenor 2^"))
    n.append(hold(0, bt(16), F(3, 4), L["A"], 4, "cadA/v0:final 1^"))
    n.append(hold(1, bt(16), F(3, 4), L["C"], 4, "cadA/v1:final 3^"))
    n.append(hold(2, bt(16), F(3, 4), L["A"], 2, "cadA/v2:final 1^"))
    return surface_sorted(n)


def main() -> None:
    notes = build()
    faults = check(notes, METRE, COMPASS)
    print(f"TRIO: {len(faults)} faults")
    for f in faults:
        print("  ", f.show(METRE))
    if faults:
        return
    m = measure(notes, METRE, 3)
    for k, v in m.items():
        if k != "envelope_median_midi_per_bar":
            print(f"  {k}: {v}")
    grid16 = sum(1 for x in notes if (x.on % F(1, 16)) == 0)
    grp = sum(1 for x in notes if (x.on % BAR) in (F(0), F(3, 8)))
    print(f"  attacks on 1/16 grid: {grid16}/{len(notes)}; on 3/8 group starts: {grp}")
    with open("out_woven_C.json", "w") as fh:
        json.dump({"notes": [[str(x.on), str(x.dur), x.sp.name(), x.sp.midi,
                              x.voice, x.prov] for x in notes],
                   "measure": {k: v for k, v in m.items()}},
                  fh, indent=1, default=str)
    import smf
    smf.write_midi("weave_C.mid", notes, 3, 6, 8, bpm=60)
    print("wrote out_woven_C.json + weave_C.mid")


if __name__ == "__main__":
    main()
