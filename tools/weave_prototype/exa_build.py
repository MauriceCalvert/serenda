"""Example A: the WOVEN realization. 17 bars, A minor, 3 voices.

Itinerary: i (exposition) -> episode 1 (desc) -> III (entries + cadence in C)
-> episode 2 (asc, voice-exchanged cells) -> stretto @+3 (iv, apex) ->
stretto @0 (rounding) -> iv -> V(4-3/9-8 susp, ficta G#) -> i.

Every note's provenance: entry statements (perm/seat/transposition transport of
the certified complex), episode cells (gate-certified model M1 + copies),
dwells (octave-reseated cell tones), cadence clausulas (grammar formulas).
"""
from __future__ import annotations

import json
from fractions import Fraction as F
from typing import Dict, List, Optional, Tuple

from exa_data import COMPASS, KEY, LINES, METRE
from gate import check
from mine import measure
from pitch_model import Line, Note, SP, surface_sorted, realize
from probe2 import slice_line

S, CS1, CS2 = LINES["S"], LINES["CS1"], LINES["CS2"]
HI = slice_line(S, 3, 8)     # E' C' B A G  (S-tail cell)
LO = slice_line(CS1, 0, 3)   # C D E        (CS1-head cell)
BAR = METRE.bar


def stmt(voice: int, line: Line, k: int, seat: int, t0: F, prov: str,
         ficta: Optional[Dict[int, int]] = None,
         drop_head: int = 0, drop_tail: int = 0) -> List[Note]:
    tl = line.transposed(k) if k else line
    return realize(tl, KEY, seat, voice, t0, prov, ficta=ficta,
                   drop_head=drop_head, drop_tail=drop_tail)


def hold(voice: int, t0: F, dur: F, letter: int, octave: int, prov: str,
         alt: int = 0) -> Note:
    return Note(voice, t0, dur, SP(letter, alt, octave), prov)


L = {c: i for i, c in enumerate("CDEFGAB")}


def build() -> List[Note]:
    n: List[Note] = []
    # ---- exposition (i), bars 1-4 ---------------------------------------
    n += stmt(0, S, 0, 30, F(0), "b1/v0:S@0")                     # E4..E5 solo
    n += stmt(1, S, 4, 27, F(1), "b2/v1:S@+4")                    # answer B3..B4
    n += stmt(0, CS1, 4, 32, F(1), "b2/v0:CS1@+4")                # G4..C5
    n += stmt(0, CS2, 0, 35, F(2), "b3/v0:CS2@0")                 # trio @0
    n += stmt(1, CS1, 0, 28, F(2), "b3/v1:CS1@0")
    n += stmt(2, S, 0, 16, F(2), "b3/v2:S@0")
    n += stmt(0, CS1, 4, 32, F(3), "b4/v0:CS1@+4")                # trio @+4
    n += stmt(1, CS2, 4, 32, F(3), "b4/v1:CS2@+4", ficta={3: +1})  # F# repair
    n += stmt(2, S, 4, 20, F(3), "b4/v2:S@+4")
    # ---- episode 1 (bars 5-6): M1 descending x4, lands on V-of-III ------
    for c, (kk, sh, sl) in enumerate([(0, 30, 21), (-1, 29, 20),
                                      (-2, 28, 19), (-3, 27, 18)]):
        t = F(4) + c * F(1, 2)
        n += stmt(0, HI, kk, sh, t, f"ep1.c{c}/v0:{HI.name}@{kk}")
        n += stmt(2, LO, kk, sl, t, f"ep1.c{c}/v2:{LO.name}@{kk}")
    n.append(hold(1, F(4), F(1, 2), L["G"], 4, "ep1.c0/v1:dwell(S[3:8].n4)"))
    n.append(hold(1, F(19, 4), F(1, 4), L["D"], 4, "ep1.c1/v1:dwell(S[3:8]@-1.n0-8ve)"))
    n.append(hold(1, F(5), F(1, 2), L["E"], 4, "ep1.c2/v1:dwell(S[3:8]@-2.n4)"))
    n.append(hold(1, F(11, 2), F(1, 2), L["D"], 4, "ep1.c3/v1:dwell(S[3:8]@-3.n4)"))
    # ---- III (C region), bars 7-9: entry, counter, bass statement -------
    n += stmt(0, S, 2, 32, F(6), "e3.1/v0:S@+2")                  # G4..G5
    n += stmt(1, CS1, 2, 30, F(6), "e3.1/v1:CS1@+2")
    n += stmt(2, CS2, 2, 23, F(6), "e3.1/v2:CS2@+2")
    n += stmt(1, S, 2, 25, F(7), "e3.2/v1:S@+2")                  # G3..G4
    n += stmt(0, CS1, 2, 30, F(7), "e3.2/v0:CS1@+2")              # E4..A4
    n += stmt(2, CS2, 2, 23, F(7), "e3.2/v2:CS2@+2", drop_head=1)  # breath, then B2
    n += stmt(2, S, 2, 25, F(8), "e3.3/v2:S@+2")                  # G3..G4 (tenor)
    n += stmt(0, CS2, 2, 37, F(8), "e3.3/v0:CS2@+2")              # E5 B4 C5 D5
    n += stmt(1, CS1, 2, 30, F(8), "e3.3/v1:CS1@+2")
    # ---- cadence in C, bar 10 first half (arrival elides into ep2) ------
    n.append(hold(2, F(9), F(1, 4), L["D"], 4, "cadC/v2:clausula-bass 2^"))
    n.append(hold(2, F(37, 4), F(1, 4), L["G"], 3, "cadC/v2:clausula-bass 5^"))
    n.append(hold(0, F(9), F(1, 2), L["F"], 5, "cadC/v0:CS1[3:5]aug sus"))
    n.append(hold(1, F(9), F(7, 16), L["F"], 4, "cadC/v1:CS1[3:5]@0 prep+sus"))
    n.append(hold(1, F(151, 16), F(1, 16), L["E"], 4, "cadC/v1:CS1[3:5]@0 res"))
    # ---- episode 2 (bars 10.5-12): M1 ascending x3, VOICE-EXCHANGED -----
    # v0's resolution E5 at 9.5 IS the first cell note (elision)
    ep2 = [
        (0, HI, 0, 30, "hi", 0), (2, LO, 0, 21, "lo", 0),   # c0: v0 hi, v2 lo
        (0, LO, 1, 36, "lo", 0), (2, HI, 1, 17, "hi", 0),   # c1: exchanged
        (0, LO, 2, 37, "lo", 0), (2, HI, 2, 18, "hi", 1),   # c2: bass breath first
    ]
    for c in range(3):
        t = F(19, 2) + c * F(1, 2)
        for voice, cell, kk, seat, tag, dh in ep2[2 * c:2 * c + 2]:
            n += stmt(voice, cell, kk, seat, t,
                      f"ep2.c{c}/v{voice}:{cell.name}@{kk}({tag})", drop_head=dh)
    n.append(hold(1, F(39, 4), F(1, 4), L["G"], 3, "ep2.c0/v1:dwell(S[3:8].n4-8ve)"))
    n.append(hold(1, F(10), F(1, 2), L["A"], 3, "ep2.c1/v1:dwell(S[3:8]@+1.n4+8ve)"))
    n.append(hold(1, F(21, 2), F(1, 2), L["G"], 3, "ep2.c2/v1:dwell(S[3:8]@+2.n0-8ve)"))
    # ---- stretto @+3 (iv station, apex A5), bars 12-13 ------------------
    n += stmt(2, S, 3, 19, F(11), "st1.lead/v2:S@+3")             # A2..A3
    n += stmt(0, S, 3, 33, F(45, 4), "st1.fol/v0:S@+3", drop_tail=1)  # A4..A5 apex
    n.append(hold(1, F(11), F(1), L["F"], 3, "st1/v1:dwell(S@+3.n1-8ve)"))
    # ---- bridge, bar 13: bass steps to the home dominant ----------------
    n.append(hold(2, F(12), F(1, 2), L["D"], 3, "br/v2:CS2[3:4]@+2 aug"))
    n.append(hold(2, F(25, 2), F(1, 2), L["E"], 3, "br/v2:CS2[0:1]@+2-8ve aug"))
    # ---- stretto @0 (rounding at home), bars 14-15 ----------------------
    n += stmt(2, S, 0, 16, F(13), "st2.lead/v2:S@0")              # E2..E3
    n += stmt(1, CS1, 0, 35, F(13), "st2/v1:CS1@0")               # C5..F5 (apex)
    n += stmt(0, S, 0, 30, F(55, 4), "st2.fol/v0:S@0")            # E4..E5 (crossing)
    n += stmt(2, CS2, 0, 21, F(14), "st2tail/v2:CS2@0")
    n += stmt(1, slice_line(S, 0, 4), 0, 30, F(14), "st2tail/v1:S[0:4]@0")
    # ---- iv -> V(4-3 + 9-8 sus, ficta G#) -> i, bars 16-18 --------------
    n.append(hold(2, F(15), F(1), L["D"], 3, "cadA/v2:clausula-bass 4^"))
    n.append(hold(0, F(15), F(3, 2), L["A"], 4, "cadA/v0:S[6:8]aug prep+sus4"))
    n.append(hold(1, F(15), F(3, 2), L["F"], 4, "cadA/v1:CS1[3:5]aug prep+sus9"))
    n.append(hold(2, F(16), F(1), L["E"], 3, "cadA/v2:clausula-bass 5^"))
    n.append(hold(0, F(33, 2), F(1, 2), L["G"], 4, "cadA/v0:S[6:8]aug res (ficta)", alt=+1))
    n.append(hold(1, F(33, 2), F(1, 2), L["E"], 4, "cadA/v1:CS1[3:5]aug res"))
    n.append(hold(0, F(17), F(1), L["A"], 4, "cadA/v0:final 1^"))
    n.append(hold(1, F(17), F(1), L["C"], 4, "cadA/v1:final 3^"))
    n.append(hold(2, F(17), F(1), L["A"], 2, "cadA/v2:final 1^"))
    return surface_sorted(n)


def _cell_median(notes: List[Note], voice: int) -> float:
    ns = sorted((x for x in notes if x.voice == voice), key=lambda x: x.on)
    cells, run_start, prev_off = [], ns[0].on, ns[0].off
    for x in ns[1:]:
        if x.on > prev_off:
            cells.append(float((prev_off - run_start) * 4))
            run_start = x.on
        prev_off = max(prev_off, x.off)
    cells.append(float((prev_off - run_start) * 4))
    cells.sort()
    m = len(cells)
    return cells[m // 2] if m % 2 else (cells[m // 2 - 1] + cells[m // 2]) / 2


def grammar_rest_pass(notes: List[Note]) -> List[Note]:
    """Register-graded fragmentation: clip 1/8 (or 1/16) off long note tails,
    bass first, in deterministic order; keep only gate-clean clips. The rests
    are scheduled by the cell-length grammar, never by a reported fault."""
    targets = {2: 4.0, 1: 6.0, 0: 12.0}  # beats, bass shortest (register-graded)
    end = max(x.off for x in notes)
    for voice in (2, 1, 0):
        for clip in (F(1, 8), F(1, 16)):
            for cand in sorted((x for x in notes
                                if x.voice == voice and x.dur >= clip + F(1, 16)
                                and x.off < end), key=lambda x: x.on):
                if _cell_median(notes, voice) <= targets[voice]:
                    break
                trial = [x if x is not cand else
                         Note(x.voice, x.on, x.dur - clip, x.sp, x.prov + "+clip")
                         for x in notes]
                if not check(trial, METRE, COMPASS):
                    notes = trial
    return notes


def main() -> None:
    notes = build()
    faults = check(notes, METRE, COMPASS)
    assert not faults, [f.show(METRE) for f in faults]
    notes = grammar_rest_pass(notes)
    faults = check(notes, METRE, COMPASS)
    print(f"WOVEN: {len(faults)} faults")
    for f in faults:
        print("  ", f.show(METRE))
    if not faults:
        m = measure(notes, METRE, 3)
        for k, v in m.items():
            if k != "envelope_median_midi_per_bar":
                print(f"  {k}: {v}")
        with open("out_woven_A.json", "w") as fh:
            json.dump({"notes": [[str(x.on), str(x.dur), x.sp.name(), x.sp.midi,
                                  x.voice, x.prov] for x in notes],
                       "measure": {k: v for k, v in m.items()}},
                      fh, indent=1, default=str)
        import smf
        smf.write_midi("weave_A_woven.mid", notes, 3, 4, 4)
        print("wrote out_woven_A.json + weave_A_woven.mid")


if __name__ == "__main__":
    main()
