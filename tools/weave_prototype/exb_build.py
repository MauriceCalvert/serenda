"""Example B: the WOVEN realization. 24 bars, C major, 3/4, 4 voices.

Frame: exposition (4 staggered bar-aligned entries, S@0 alternating with the
tonal answer S@+4; recorded repair: CS1@+4 ficta n3 F->F#, deployed in the
certified +4 orderings) -> episode 1 (certified desc sequence CS1-over-CS3,
stepped seats, landing on vi) -> vi entries @-2 (deployed in the 3 certified
T-2 orderings, CS2 in the bass) -> inversion deployment (Sinv axis 4 =
G C D E G, table-certified vs CS1) -> episode 2 (certified asc sequence S/CS3,
VOICE-EXCHANGED between v1 and v3, octave-down re-seat of the certified pair)
-> IV entries @+3 (recorded repair: S ficta n2 B->Bb; certified orderings
S/CS1/CS3/CS2 and CS1/CS3/S/CS2) -> stretto 1 (table: leader 21, follower 35,
delta 1/2, over the E2 dwell) -> stretto 2 (table: leader 21, follower 28,
delta 1/4, over the E5 dwell) -> final cadence in C (bass 4^-5^-1^ clausula,
4-3 + 9-8 + 7-6 suspensions with staggered resolutions, complex-sourced).

Every note's provenance: complex-line statements (perm/seat/transposition),
certified sequence-model copies, dwells (octave-reseated chord tones of the
sounding copy per the DWELL LAW: the copy's third, never its root doubled),
or cadence clausulas.
"""
from __future__ import annotations

import json
from fractions import Fraction as F
from typing import Dict, List, Optional

from exb_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from exb_tables import invert_line
from gate import check
from mine import measure
from pitch_model import Line, Note, SP, surface_sorted, realize
from ops import seat_line

S, CS1, CS2, CS3 = LINES["S"], LINES["CS1"], LINES["CS2"], LINES["CS3"]
SINV = invert_line(S, 4)          # G C D E G, S's rhythm, certified axis
BAR = METRE.bar
L = {c: i for i, c in enumerate("CDEFGAB")}
FICTA_P4 = {3: +1}                # CS1@+4: F -> F#  (tonal answer repair)
FICTA_P3 = {2: -1}                # S@+3:  B -> Bb  (subdominant repair)


def bar(b: int) -> F:
    return (b - 1) * BAR


def stmt(voice: int, line: Line, k: int, seat: int, t0: F, prov: str,
         ficta: Optional[Dict[int, int]] = None,
         drop_head: int = 0, drop_tail: int = 0) -> List[Note]:
    tl = line.transposed(k) if k else line
    return realize(tl, KEY, seat, voice, t0, prov, ficta=ficta,
                   drop_head=drop_head, drop_tail=drop_tail)


def hold(voice: int, t0: F, dur: F, letter: int, octave: int, prov: str,
         alt: int = 0) -> Note:
    return Note(voice, t0, dur, SP(letter, alt, octave), prov)


def build() -> List[Note]:
    n: List[Note] = []
    # ---- exposition, bars 1-4 (S@0 / answer@+4 alternating) -------------
    n += stmt(1, S, 0, 28, bar(1), "b1/v1:S@0")                    # alto C4..G4
    n += stmt(0, S, 4, 32, bar(2), "b2/v0:S@+4")                   # answer G4..D5
    n += stmt(1, CS1, 4, 27, bar(2), "b2/v1:CS1@+4", ficta=FICTA_P4,
              drop_tail=3)                                          # B3 A3 G3 +breath
    n += stmt(0, CS3, 0, 37, bar(3), "b3/v0:CS3@0", drop_head=1)   # breath, G5 E5
    n += stmt(1, CS1, 0, 30, bar(3), "b3/v1:CS1@0")                # E4..G3
    n += stmt(2, S, 0, 21, bar(3), "b3/v2:S@0")                    # tenor C3..G3
    n += stmt(0, CS3, 4, 34, bar(4), "b4/v0:CS3@+4")               # B4 D5 B4
    n += stmt(2, CS1, 4, 27, bar(4), "b4/v2:CS1@+4", ficta=FICTA_P4,
              drop_head=3)                                          # breath, F#3 E3 D3
    n += stmt(3, S, 4, 18, bar(4), "b4/v3:S@+4")                   # bass G2..D3
    # ---- episode 1, bars 5-7: certified desc model CS1/CS3, stepped seats
    for c, kk in enumerate((0, -1, -2)):
        t = bar(5 + c)
        n += stmt(0, CS1, kk, 37 + kk, t, f"ep1.c{c}/v0:CS1@{kk}")
        n += stmt(2, CS3, kk, 23 + kk, t, f"ep1.c{c}/v2:CS3@{kk}")
    n.append(hold(1, bar(5), BAR, L["E"], 4, "ep1.c0/v1:dwell(CS3@0.n0+8ve)"))
    n.append(hold(1, bar(6), BAR, L["F"], 4, "ep1.c1/v1:dwell(CS3@-1.n1-8ve)"))
    n.append(hold(1, bar(7), F(5, 8), L["E"], 4, "ep1.c2/v1:dwell(CS3@-2.n1-8ve)"))
    # ---- vi station @-2, bars 8-9 (certified orderings, CS2 in the bass)
    n += stmt(0, CS3, -2, 35, bar(8), "e-vi.1/v0:CS3@-2")          # C5 E5 C5
    n += stmt(1, CS1, -2, 35, bar(8), "e-vi.1/v1:CS1@-2", drop_tail=1)
    n += stmt(2, S, -2, 26, bar(8), "e-vi.1/v2:S@-2")              # tenor A3..E4
    n += stmt(3, CS2, -2, 21, bar(8), "e-vi.1/v3:CS2@-2",
              drop_tail=1)                                          # C3 A2 C3 +breath
    n += stmt(0, CS1, -2, 35, bar(9), "e-vi.2/v0:CS1@-2", drop_tail=1)
    n += stmt(1, S, -2, 26, bar(9), "e-vi.2/v1:S@-2")              # alto A3..E4
    n += stmt(2, CS3, -2, 28, bar(9), "e-vi.2/v2:CS3@-2")          # C4 E4 C4
    n += stmt(3, CS2, -2, 21, bar(9), "e-vi.2/v3:CS2@-2")
    # ---- inversion deployment @0, bars 10-11 ----------------------------
    n += stmt(0, SINV, 0, 39, bar(10), "inv.1/v0:Sinv@0")          # G5 C5 D5 E5 G5
    n += stmt(2, CS1, 0, 30, bar(10), "inv.1/v2:CS1@0")            # E4..G3
    n += stmt(3, CS2, 0, 16, bar(10), "inv.1/v3:CS2@0")            # E2 C2 E2 C2
    n += stmt(0, CS1, 0, 37, bar(11), "inv.2/v0:CS1@0")            # E5..G4
    n += stmt(1, SINV, 0, 32, bar(11), "inv.2/v1:Sinv@0")          # G4 C4 D4 E4 G4
    n += stmt(3, CS2, 0, 16, bar(11), "inv.2/v3:CS2@0")
    # ---- episode 2, bars 12-14: certified asc model S/CS3, VOICE-EXCHANGED
    n += stmt(1, S, 0, 28, bar(12), "ep2.c0/v1:S@0(cell)")         # C4..G4
    n += stmt(3, CS3, 0, 16, bar(12), "ep2.c0/v3:CS3@0")           # E2 G2 E2
    n += stmt(1, CS3, 1, 31, bar(13), "ep2.c1/v1:CS3@+1")          # F4 A4 F4 (exch)
    n += stmt(3, S, 1, 15, bar(13), "ep2.c1/v3:S@+1(cell)")        # D2..A2 (exch)
    n += stmt(1, S, 2, 30, bar(14), "ep2.c2/v1:S@+2(cell)")        # E4..B4
    n += stmt(3, CS3, 2, 18, bar(14), "ep2.c2/v3:CS3@+2")          # G2 B2 G2
    n.append(hold(2, bar(12), BAR, L["E"], 4, "ep2.c0/v2:dwell(CS3@0.n0+2x8ve)"))
    n.append(hold(2, bar(13), BAR, L["A"], 3, "ep2.c1/v2:dwell(CS3@+1.n1-8ve)"))
    n.append(hold(2, bar(14), F(1, 2), L["G"], 3, "ep2.c2/v2:dwell(CS3@+2.n0+8ve)"))
    # ---- IV station @+3 (Bb repair), bars 15-16; soprano apex C6 --------
    n += stmt(0, S, 3, 38, bar(15), "e-iv.1/v0:S@+3", ficta=FICTA_P3)   # F5 C6..
    n += stmt(1, CS1, 3, 33, bar(15), "e-iv.1/v1:CS1@+3")          # A4..C4
    n += stmt(2, CS3, 3, 26, bar(15), "e-iv.1/v2:CS3@+3")          # A3 C4 A3
    n += stmt(3, CS2, 3, 19, bar(15), "e-iv.1/v3:CS2@+3", drop_tail=1)
    n += stmt(0, CS1, 3, 40, bar(16), "e-iv.2/v0:CS1@+3")          # A5..C5
    n += stmt(1, CS3, 3, 33, bar(16), "e-iv.2/v1:CS3@+3")          # A4 C5 A4
    n += stmt(2, S, 3, 24, bar(16), "e-iv.2/v2:S@+3", ficta=FICTA_P3)   # F3 C4..
    n += stmt(3, CS2, 3, 19, bar(16), "e-iv.2/v3:CS2@+3")          # A2 F2 A2 F2
    # ---- stretto 1, bars 17-18: table (21, 35, delta 1/2, E2 dwell) -----
    n += stmt(2, S, 0, 21, bar(17), "st1.lead/v2:S@0")
    n += stmt(2, S, 0, 21, bar(18), "st1.lead2/v2:S@0")
    n += stmt(1, S, 0, 35, bar(17) + F(1, 2), "st1.fol/v1:S@0")    # C5..G5 apex
    n.append(hold(3, bar(17), 2 * BAR, L["E"], 2, "st1/v3:dwell(S@0.n3-8ve)"))
    # ---- stretto 2, bars 19-20: table (21, 28, delta 1/4, E5 dwell) -----
    n += stmt(3, S, 0, 21, bar(19), "st2.lead/v3:S@0")
    n += stmt(3, S, 0, 21, bar(20), "st2.lead2/v3:S@0")
    n += stmt(2, S, 0, 28, bar(19) + F(1, 4), "st2.fol/v2:S@0")    # C4..G4
    n.append(hold(0, bar(19), F(19, 16), L["E"], 5, "st2/v0:dwell(S@0.n3+8ve)"))
    n.append(hold(1, bar(19) + F(1, 2), F(1), L["E"], 4, "st2/v1:dwell(S@0.n3)"))
    # ---- final cadence in C, bars 21-24 (finals held through bar 24) ----
    n.append(hold(0, bar(20) + F(1, 2), F(3, 2), L["C"], 5,
                  "cadC/v0:S[4:5]aug prep+sus4"))
    n.append(hold(0, bar(22) + F(1, 2), F(1, 4), L["B"], 4,
                  "cadC/v0:CS1@+4[0:1]2x res 3^ofV"))
    n.append(hold(0, bar(23), F(3, 2), L["C"], 5, "cadC/v0:final 1^"))
    n.append(hold(1, bar(21), F(5, 4), L["A"], 4, "cadC/v1:CS3@+3[0:1]aug prep+sus9"))
    n.append(hold(1, bar(22) + F(1, 2), F(1, 4), L["G"], 4, "cadC/v1:res 5^"))
    n.append(hold(1, bar(23), F(3, 2), L["E"], 4, "cadC/v1:final 3^"))
    n.append(hold(2, bar(21), F(1), L["F"], 4, "cadC/v2:CS2@+3[1:2]aug prep+sus7"))
    n.append(hold(2, bar(22) + F(1, 4), F(1, 2), L["E"], 4, "cadC/v2:res"))
    n.append(hold(2, bar(23), F(3, 2), L["C"], 4, "cadC/v2:final 1^"))
    n.append(hold(3, bar(21), BAR, L["F"], 2, "cadC/v3:clausula-bass 4^"))
    n.append(hold(3, bar(22), BAR, L["G"], 2, "cadC/v3:clausula-bass 5^"))
    n.append(hold(3, bar(23), F(3, 2), L["C"], 3, "cadC/v3:final 1^"))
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
    targets = {3: 3.0, 2: 4.5, 1: 6.0, 0: 9.0}  # beats, bass shortest
    end = max(x.off for x in notes)
    for voice in (3, 2, 1, 0):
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


NAMES = ["S", "CS1", "CS2", "CS3"]


def build_foil(n_bars: int = 24) -> List[Note]:
    """The rotation-wall foil: the aligned complex, all four voices, every
    bar, with the line-to-voice map rotated one step per bar (period 4)."""
    notes: List[Note] = []
    for b in range(n_bars):
        for v in range(4):
            nm = NAMES[(v + b) % 4]
            seat = seat_line(LINES[nm], KEY, BANDS[v], CENTERS[v])
            notes += stmt(v, LINES[nm], 0, seat, b * BAR, f"FOIL.b{b + 1}/v{v}:{nm}@0")
    return surface_sorted(notes)


def report_foil() -> None:
    foil = build_foil()
    faults = check(foil, METRE, COMPASS)
    kinds: Dict[str, int] = {}
    for f in faults:
        kinds[f.kind] = kinds.get(f.kind, 0) + 1
    print(f"\n== FOIL (fixed period-4 rotation, 24 bars): {len(faults)} faults {kinds}")
    for f in faults[:10]:
        print("   ", f.show(METRE))
    lit = kinds.get("literal_repeat", 0)
    print(f"  literal_repeat fired: {lit} time(s)")
    print("  Rotation-wall argument: the gate's literal_repeat fires on")
    print("  CONSECUTIVE identical bars/contours only, so a fixed rotation of")
    print("  period p rotating N=4 lines either repeats a voice's bar")
    print("  consecutively (p < N: some voice keeps its line 2+ bars, tripping")
    print("  literal_repeat at 3) or cycles exactly (p = N, as here) -- each")
    print("  voice then restates its bar every 4 bars forever: no development,")
    print("  merely below the checker's consecutive-repeat radar. Its dead")
    print("  signature is measured instead:")
    m = measure(foil, METRE, 4)
    bearer = m["subject_bearer_timeline"]
    flips = sum(1 for a, b in zip(bearer, bearer[1:])
                if a is not None and b is not None and a != b)
    print(f"  rest_pct per voice: {m['rest_pct']}  (0.0 everywhere = the wall)")
    print(f"  all-attack pct of all-sounding slots: {m['all_attack_pct_of_all_sound']}")
    print(f"  bearer flicker: {flips}/{len(bearer) - 1} bar-boundaries switch "
          f"= {flips / (len(bearer) - 1):.2f}/bar (per-bar hop, no tenure)")
    print(f"  subject tenure spans: {m['subject_tenure_spans']} (all length 1)")
    print("  transposition levels deployed: {0} -- zero modulation; final bar =")
    print("  bar 24 of the same loop -- zero cadence; texture constant (every")
    print("  voice sounds every bar at fixed density).")


def main() -> None:
    notes = build()
    faults = check(notes, METRE, COMPASS)
    assert not faults, [f.show(METRE) for f in faults]
    notes = grammar_rest_pass(notes)
    faults = check(notes, METRE, COMPASS)
    print(f"WOVEN B: {len(faults)} faults after grammar rest pass")
    for f in faults:
        print("  ", f.show(METRE))
    assert not faults
    m = measure(notes, METRE, 4)
    for k, v in m.items():
        if k != "envelope_median_midi_per_bar":
            print(f"  {k}: {v}")
    print("\n== 4-voice legibility block")
    print(f"  median_midi per voice: {m['median_midi']}")
    print(f"  crossing_pct_of_pair_slots: {m['crossing_pct_of_pair_slots']}")
    print(f"  subject_bearer_timeline: {m['subject_bearer_timeline']}")
    print(f"  subject_tenure_spans: {m['subject_tenure_spans']}")
    with open("out_woven_B.json", "w") as fh:
        json.dump({"notes": [[str(x.on), str(x.dur), x.sp.name(), x.sp.midi,
                              x.voice, x.prov] for x in notes],
                   "measure": {k: v for k, v in m.items()}},
                  fh, indent=1, default=str)
    import smf
    smf.write_midi("weave_B.mid", notes, 4, 3, 4)
    print("wrote out_woven_B.json + weave_B.mid")
    report_foil()
    print("\n== certified tables summary (recomputed live)")
    from exb_tables import (inversion_table, level_perm_table, sequence_models,
                            stretto_table)
    level_perm_table()
    stretto_table()
    inversion_table()
    sequence_models()


if __name__ == "__main__":
    main()
