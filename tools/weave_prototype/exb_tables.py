"""Certified tables for Example B: transposition levels (with the tonal-answer
repair), stretto table, melodic-inversion table, and 2-voice sequence models."""
from __future__ import annotations

from fractions import Fraction as F
from typing import Dict, List, Optional, Tuple

from exb_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from gate import check
from pitch_model import Line, surface_sorted, realize
from ops import seat_candidates, seat_line

NAMES = ["S", "CS1", "CS2", "CS3"]


def _seat_or_none(line: Line, voice: int) -> Optional[int]:
    cands = seat_candidates(line, KEY, BANDS[voice])
    if not cands:
        return None
    return seat_line(line, KEY, BANDS[voice], CENTERS[voice])


def _home_block(k: int, ficta_line: Optional[str] = None,
                ficta: Optional[Dict[int, int]] = None) -> Optional[List]:
    """Two looped statements of the whole complex @k, home perm, band seats."""
    notes: List = []
    for v, nm in enumerate(NAMES):
        ln = LINES[nm].transposed(k) if k else LINES[nm]
        seat = _seat_or_none(ln, v)
        if seat is None:
            return None
        fc = ficta if (ficta_line == nm) else None
        for rep in range(2):
            notes += realize(ln, KEY, seat, v, rep * METRE.bar, f"T{k}r{rep}", ficta=fc)
    return surface_sorted(notes)


def transposition_levels() -> List[int]:
    print("== whole-complex transposition levels (home perm, 2 statements)")
    clean: List[int] = []
    for k in range(-3, 5):
        notes = _home_block(k)
        if notes is None:
            print(f"  T{k:+d}: no seat")
            continue
        faults = check(notes, METRE, COMPASS)
        kinds = sorted({f.kind for f in faults})
        print(f"  T{k:+d}: {'CLEAN' if not faults else f'{len(faults)} faults {kinds}'}")
        if not faults:
            clean.append(k)
    return clean


def answer_repair() -> Optional[Tuple[str, int, int]]:
    """If T+4 faults, find the minimal one-note ficta repair (the tonal answer)."""
    base = _home_block(4)
    assert base is not None
    if not check(base, METRE, COMPASS):
        print("== T+4 is clean unrepaired; no tonal-answer ficta needed")
        return None
    print("== T+4 repair search (one-note ficta):")
    for nm in NAMES:
        for idx in range(len(LINES[nm].degrees)):
            for alt in (+1, -1):
                notes = _home_block(4, ficta_line=nm, ficta={idx: alt})
                if notes is not None and not check(notes, METRE, COMPASS):
                    deg = LINES[nm].transposed(4).degrees[idx]
                    print(f"  REPAIR: {nm}@+4 note {idx} alt {alt:+d} "
                          f"(degree {deg} -> ficta) certifies CLEAN")
                    return (nm, idx, alt)
    print("  NO one-note repair found")
    return None


def stretto_table() -> List[Tuple[int, F, int, int, Optional[int]]]:
    """S vs S: (offset k, delta, leader seat, follower seat, dwell) clean sets.

    Leader loops twice in the tenor band; follower enters delta later above.
    dwell = None certifies the bare pair; dwell = a bass d7 certifies the pair
    over a sustained third-of-the-copy dwell tone (E under S@0), which is how
    the piece deploys a stretto (the dwell completes 6/4 verticals).
    """
    print("== stretto table: S vs S (leader v2, follower v0/v1, opt. v3 dwell)")
    from pitch_model import Note, SP
    S = LINES["S"]
    out: List[Tuple[int, F, int, int, Optional[int]]] = []
    lead_seat = _seat_or_none(S, 2)
    assert lead_seat is not None
    for k in range(0, 5):
        fol_line = S.transposed(k) if k else S
        for delta in (F(1, 4), F(1, 2)):
            for fol_seat in seat_candidates(fol_line, KEY, BANDS[0]):
                # dwell = (d7, voice, octave-shift of the pair): the third of
                # the S@0 copy re-seated by octaves -- E2 below (bass dwell) or
                # E5 above (soprano dwell; the pair drops into v3/v2, shifted
                # down 7 diatonic steps or not at all).
                for dwell in (None, (16, 3, 0), (37, 0, 7), (37, 0, 0)):
                    down = 0 if dwell is None else dwell[2]
                    lv, fv = (2, 0) if (dwell is None or dwell[1] == 3) else (3, 2)
                    notes: List = []
                    for rep in range(2):
                        notes += realize(S, KEY, lead_seat - down, lv,
                                         rep * METRE.bar, "lead")
                    notes += realize(fol_line, KEY, fol_seat - down, fv, delta, "fol")
                    span = [n for n in notes if n.on < METRE.bar + delta]
                    comp = {lv: COMPASS[lv], fv: COMPASS[fv]}
                    if dwell is not None:
                        d7, dv = dwell[0], dwell[1]
                        end = max(n.off for n in span)
                        span = span + [Note(dv, F(0), end, SP(d7 % 7, 0, d7 // 7),
                                            "dwell")]
                        comp = dict(comp)
                        comp[dv] = COMPASS[dv]
                    ok = True
                    for x in span:
                        lo, hi = comp[x.voice]
                        if not lo <= x.sp.midi <= hi:
                            ok = False
                    if ok and not check(surface_sorted(span), METRE, comp):
                        out.append((k, delta, lead_seat - down, fol_seat - down,
                                    None if dwell is None else dwell[0]))
    for k, delta, ls, fs, dw in out:
        tag = "bare" if dw is None else f"over dwell d7={dw}"
        print(f"  S(seat {ls}) vs S@{k:+d}(seat {fs}), delta {delta}, {tag}: CLEAN")
    if not out:
        print("  NONE")
    return out


def invert_line(line: Line, c: int) -> Line:
    """Diatonic mirror: degree d -> ((c - (d-1)) % 7) + 1, pls negated."""
    degs = tuple(((c - (d - 1)) % 7) + 1 for d in line.degrees)
    pls = tuple(-p for p in line.pls)
    return Line(degs, line.durs, pls, f"{line.name}inv{c}")


def inversion_table() -> List[Tuple[int, str]]:
    """Mirror axes c such that inverted-S against a CS is clean over 2 bars."""
    print("== melodic inversion: S mirrored, against each CS (2 looped bars)")
    out: List[Tuple[int, str]] = []
    for c in range(7):
        si = invert_line(LINES["S"], c)
        for nm in ("CS1", "CS2", "CS3"):
            ok_both = True
            for hi, lo in ((si, LINES[nm]), (LINES[nm], si)):
                sh, sl = _seat_or_none(hi, 0), _seat_or_none(lo, 3)
                if sh is None or sl is None:
                    ok_both = False
                    break
                notes: List = []
                for rep in range(2):
                    notes += realize(hi, KEY, sh, 0, rep * METRE.bar, "h")
                    notes += realize(lo, KEY, sl, 3, rep * METRE.bar, "l")
                if check(surface_sorted(notes), METRE, {0: COMPASS[0], 3: COMPASS[3]}):
                    ok_both = False
                    break
            if ok_both:
                out.append((c, nm))
                print(f"  Sinv(axis {c}) over/under {nm}: CLEAN "
                      f"(degrees {si.degrees})")
    if not out:
        print("  NONE")
    return out


FICTA: Dict[int, Tuple[str, Dict[int, int]]] = {
    4: ("CS1", {3: +1}),   # F -> F#: the dominant answer's leading tone
    3: ("S", {2: -1}),     # B -> Bb: the subdominant region's flat
}


def level_perm_table() -> Dict[int, List[str]]:
    """Per level: which of the 24 register orderings certify clean
    (2 looped statements, band seats, recorded ficta applied)."""
    from itertools import permutations
    print("== deployable register orderings per level (with recorded ficta)")
    out: Dict[int, List[str]] = {}
    for k in range(-3, 5):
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
                    notes += realize(lines[nm], KEY, seat, v, rep * METRE.bar,
                                     "c", ficta=fc)
            if not bad and not check(surface_sorted(notes), METRE, COMPASS):
                clean.append("/".join(perm))
        out[k] = clean
        note = f" +ficta {fic[0]}{fic[1]}" if fic else ""
        print(f"  T{k:+d}{note}: {len(clean)}/24 perms clean")
    return out


def sequence_models() -> List[Tuple[str, str, int]]:
    """Full-bar 2-voice cell pairs with COHERENT STEPPED SEATS
    (seat_c = seat_0 + direction*c), verified over 3 descending and 3
    ascending diatonic copies."""
    print("== sequence models: full-bar (top, bottom), stepped seats, 3 copies")
    out: List[Tuple[str, str, int]] = []
    pairs = [("CS1", "CS3"), ("CS3", "CS1"), ("S", "CS3"), ("CS3", "S"),
             ("S", "CS2"), ("CS2", "S"), ("CS2", "CS3"), ("CS3", "CS2"),
             ("S", "CS1"), ("CS1", "S"), ("CS1", "CS2"), ("CS2", "CS1")]
    for top_nm, bot_nm in pairs:
        for direction in (-1, +1):
            st0, sb0 = _seat_or_none(LINES[top_nm], 0), _seat_or_none(LINES[bot_nm], 3)
            assert st0 is not None and sb0 is not None
            notes: List = []
            for cpy in range(3):
                k = direction * cpy
                top = LINES[top_nm].transposed(k) if k else LINES[top_nm]
                bot = LINES[bot_nm].transposed(k) if k else LINES[bot_nm]
                notes += realize(top, KEY, st0 + k, 0, cpy * METRE.bar, f"c{cpy}t")
                notes += realize(bot, KEY, sb0 + k, 3, cpy * METRE.bar, f"c{cpy}b")
            if not check(surface_sorted(notes), METRE, {0: COMPASS[0], 3: COMPASS[3]}):
                out.append((top_nm, bot_nm, direction))
                print(f"  {top_nm} over {bot_nm} dir {direction:+d}: CLEAN")
    if not out:
        print("  NONE")
    return out


if __name__ == "__main__":
    transposition_levels()
    answer_repair()
    level_perm_table()
    stretto_table()
    inversion_table()
    sequence_models()
