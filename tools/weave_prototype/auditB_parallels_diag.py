"""Diagnostic: how often the stationary-voice and breath exemptions fired."""
import json
from fractions import Fraction
from itertools import combinations

PATH = (r"C:\Users\Momo\AppData\Local\Temp\claude"
        r"\D--projects-Barok-barok-source-serenda"
        r"\797074b0-6ede-4077-b7bc-3c7bdca9e646\scratchpad\weave\out_woven_B.json")
BAR = Fraction(3, 4)
BREATH = Fraction(1, 8)
LETTERS = "CDEFGAB"

data = json.load(open(PATH, encoding="utf-8"))
notes = [(Fraction(o), Fraction(d), n, int(m), int(v), p)
         for o, d, n, m, v, p in data["notes"]]
vids = sorted({n[4] for n in notes})
pv = {v: sorted((n for n in notes if n[4] == v), key=lambda n: n[0])
      for v in vids}
rests = {v: [(vn[i - 1][0] + vn[i - 1][1], vn[i][0])
             for i in range(1, len(vn))
             if vn[i][0] > vn[i - 1][0] + vn[i - 1][1]]
         for v, vn in pv.items()}


def snd(v, t):
    h = [n for n in pv[v] if n[0] <= t < n[0] + n[1]]
    return h[0] if h else None


def pc(na, nb):
    m = abs(na[3] - nb[3]) % 12
    if m == 0:
        return "P8"
    if m != 7:
        return None
    lo, hi = (na, nb) if na[3] < nb[3] else (nb, na)
    return "P5" if (LETTERS.index(hi[2][0]) - LETTERS.index(lo[2][0])) % 7 == 4 else None


saved = 0
stationary_saved = 0
for a, b in combinations(vids, 2):
    ats = sorted({n[0] for n in pv[a]} | {n[0] for n in pv[b]})
    moms = []
    for t in ats:
        na, nb = snd(a, t), snd(b, t)
        if na and nb and (na[0] == t or nb[0] == t):
            moms.append((t, na, nb, pc(na, nb)))
    for i in range(1, len(moms)):
        t0, na0, nb0, c0 = moms[i - 1]
        t, na, nb, c = moms[i]
        if c is None or c0 != c:
            continue
        both_move = na0[3] != na[3] and nb0[3] != nb[3]
        if not both_move:
            stationary_saved += 1
            continue
        br = any(gs >= t0 and ge <= t and ge - gs >= BREATH
                 for v in (a, b) for gs, ge in rests[v])
        if br:
            saved += 1
            bar = int(t0 // BAR) + 1
            print(f"breath-exempt: v{a}-v{b} {c} bar{bar} t {t0}->{t} "
                  f"{na0[2]},{nb0[2]} -> {na[2]},{nb[2]}")

print(f"same-class successive pairs saved by a stationary voice: {stationary_saved}")
print(f"same-class both-move pairs saved by breath >= 1/8: {saved}")
