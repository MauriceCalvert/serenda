"""Operators and certified tables: seating, aligned blocks, displacement search."""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from pitch_model import Key, Line, Metre, Note, realize
from gate import check

Band = Tuple[int, int]  # midi inclusive


def seat_candidates(line: Line, key: Key, band: Band) -> List[int]:
    """All seats (d7 of the pl=0 reference) that keep the whole line inside band."""
    residue = (key.degree_letter(line.degrees[0]) - line.pls[0]) % 7
    out: List[int] = []
    for seat in range(residue, 80, 7):
        notes = realize(line, key, seat, 0, Fraction(0), "probe")
        midis = [n.sp.midi for n in notes]
        if band[0] <= min(midis) and max(midis) <= band[1]:
            out.append(seat)
    return out


def seat_line(line: Line, key: Key, band: Band, center: int) -> int:
    """Deterministic: the in-band seat whose realized median is closest to center."""
    best: Optional[Tuple[int, int]] = None
    for seat in seat_candidates(line, key, band):
        notes = realize(line, key, seat, 0, Fraction(0), "probe")
        midis = sorted(n.sp.midi for n in notes)
        med = midis[len(midis) // 2]
        score = abs(med - center)
        if best is None or score < best[0]:
            best = (score, seat)
    assert best is not None, f"no seat for {line.name} in band {band} ({key.name()})"
    return best[1]


def aligned_block(assign: Sequence[Tuple[int, Line, int]], key: Key, start: Fraction,
                  prov: str, shifts: Optional[Dict[int, Fraction]] = None,
                  ficta: Optional[Dict[int, Dict[int, int]]] = None,
                  drops: Optional[Dict[int, Tuple[int, int]]] = None) -> List[Note]:
    """assign = [(voice, line, seat_d7)]; shifts/ficta/drops keyed by voice."""
    notes: List[Note] = []
    for voice, line, seat in assign:
        dt = (shifts or {}).get(voice, Fraction(0))
        dh, dtl = (drops or {}).get(voice, (0, 0))
        notes += realize(line, key, seat, voice, start + dt,
                         f"{prov}/v{voice}:{line.name}",
                         ficta=(ficta or {}).get(voice), drop_head=dh, drop_tail=dtl)
    return notes


def gate_clean(notes: Sequence[Note], metre: Metre, compass: Dict[int, Band]) -> bool:
    return not check(notes, metre, compass)


def displacement_table(lines: Dict[str, Line], key: Key, metre: Metre,
                       compass: Dict[int, Band], bands: Dict[int, Band],
                       centers: Dict[int, int],
                       deltas: Sequence[Fraction]) -> List[Tuple[str, Fraction, str]]:
    """Which single-voice time shifts of the aligned 3-line complex stay clean.

    Returns [(shifted_line_name, delta, perm_key)] over all voice-permutations
    of {S,CS1,CS2} with default per-band seats, shifting one voice by delta and
    truncating the run to two aligned statements so seams are exercised.
    """
    from itertools import permutations
    ok: List[Tuple[str, Fraction, str]] = []
    names = sorted(lines)
    for perm in permutations(names):
        assign = []
        for voice, nm in enumerate(perm):
            seat = seat_line(lines[nm], key, bands[voice], centers[voice])
            assign.append((voice, lines[nm], seat))
        for voice, nm in enumerate(perm):
            for delta in deltas:
                notes = []
                for rep in range(2):
                    t0 = rep * metre.bar
                    notes += aligned_block(assign, key, t0, f"d{rep}",
                                           shifts={voice: delta})
                if delta > 0:
                    notes = [n for n in notes if n.off <= 2 * metre.bar]
                if gate_clean(notes, metre, compass):
                    ok.append((nm, delta, "/".join(perm)))
    return ok
