"""Independent check of the bearer-span claim ('spans up to 3 bars') for out_woven_B.json.

Recomputes, from the notes alone (provenance tags), per-bar subject-bearing voices under
several countings, and reports the max consecutive-bar tenure run under each:
  (A) sole-dominant bearer per bar: the voice with the greatest total duration of S-provenance
      material in the bar (the artifact's own subject_bearer_timeline rule, verified against it);
  (B) any-bearer: every voice with any S-provenance attack in the bar counts; run = consecutive
      bars in which a given voice is among the bearers;
  (C) contiguous chained statement: longest contiguous span (in bars) of chained S fragments in
      one voice.
"""
from __future__ import annotations

import json
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

BAR = Fraction(3, 4)
N_BARS = 24

path = "C:/Users/Momo/AppData/Local/Temp/claude/D--projects-Barok-barok-source-serenda/797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave/out_woven_B.json"
data = json.load(open(path, encoding="utf-8"))
notes = [(Fraction(o), Fraction(d), name, midi, v, prov) for o, d, name, midi, v, prov in data["notes"]]

def is_subject(prov: str) -> bool:
    # provenance like 'b17/v2:S@+4.n3' ; subject material is tag 'S' exactly (not CS1/CS2)
    tag = prov.split(":", 1)[1] if ":" in prov else prov
    return tag.startswith("S@")

# ---- per-bar subject duration per voice --------------------------------------------------
subj_dur: List[Dict[int, Fraction]] = [dict() for _ in range(N_BARS)]
subj_attack: List[Dict[int, int]] = [dict() for _ in range(N_BARS)]
for onset, dur, name, midi, v, prov in notes:
    if not is_subject(prov):
        continue
    # split the note across the bars it covers
    t = onset
    end = onset + dur
    while t < end:
        b = int(t // BAR)
        bar_end = (b + 1) * BAR
        seg = min(end, bar_end) - t
        if 0 <= b < N_BARS:
            subj_dur[b][v] = subj_dur[b].get(v, Fraction(0)) + seg
            if t == onset:
                subj_attack[b][v] = subj_attack[b].get(v, 0) + 1
        t = min(end, bar_end)

# (A) sole-dominant bearer per bar
dominant: List[Optional[int]] = []
for b in range(N_BARS):
    if not subj_dur[b]:
        dominant.append(None)
        continue
    best = max(subj_dur[b].items(), key=lambda kv: (kv[1], -kv[0]))
    ties = [v for v, d in subj_dur[b].items() if d == best[1]]
    dominant.append(best[0] if len(ties) == 1 else min(ties))

def runs(timeline: List[Optional[int]]) -> List[Tuple[Optional[int], int]]:
    out: List[Tuple[Optional[int], int]] = []
    for x in timeline:
        if out and out[-1][0] == x:
            out[-1] = (x, out[-1][1] + 1)
        else:
            out.append((x, 1))
    return out

dom_runs = [(v, n) for v, n in runs(dominant) if v is not None]
max_dom = max(n for _, n in dom_runs)

# (B) any-bearer (attack-based): voice is a bearer in bar b if it attacks S material there
any_bearer: List[List[int]] = [sorted(subj_attack[b].keys()) for b in range(N_BARS)]
max_any: Dict[int, int] = {}
for v in range(4):
    best = cur = 0
    for b in range(N_BARS):
        cur = cur + 1 if v in any_bearer[b] else 0
        best = max(best, cur)
    max_any[v] = best

# (C) contiguous chained S statements per voice (gap-free note chains of S provenance)
chains: List[Tuple[int, Fraction, Fraction]] = []  # (voice, start, end)
per_voice: Dict[int, List[Tuple[Fraction, Fraction]]] = {v: [] for v in range(4)}
for onset, dur, name, midi, v, prov in sorted(notes, key=lambda r: (r[4], r[0])):
    if is_subject(prov):
        per_voice[v].append((onset, onset + dur))
for v, segs in per_voice.items():
    if not segs:
        continue
    cur_s, cur_e = segs[0]
    for s, e in segs[1:]:
        if s <= cur_e:  # contiguous or overlapping
            cur_e = max(cur_e, e)
        else:
            chains.append((v, cur_s, cur_e))
            cur_s, cur_e = s, e
    chains.append((v, cur_s, cur_e))
max_chain = max((e - s) / BAR for _, s, e in chains)

# ---- compare against the artifact's own measure ------------------------------------------
mt = data["measure"]["subject_bearer_timeline"]
spans = data["measure"]["subject_tenure_spans"]

print("recomputed dominant timeline:", dominant)
print("artifact  bearer   timeline:", mt)
print("match:", [d for d in dominant] == mt)
print("dominant runs:", dom_runs)
print("MAX dominant-bearer run (bars):", max_dom)
print("artifact tenure spans:", spans, " max:", max(n for _, n in spans))
print("any-bearer per-bar:", any_bearer)
print("MAX any-bearer run per voice:", max_any)
print("chains (voice, start_bar1, end_bar1, len_bars):",
      [(v, float(s / BAR) + 1, float(e / BAR) + 1, float((e - s) / BAR)) for v, s, e in chains if (e - s) >= BAR])
print("MAX contiguous chained span (bars):", float(max_chain))

verdict_A = max_dom == 3
print()
print("Counting (A) dominant-bearer-per-bar (the artifact's own rule, reproduced) yields max run =", max_dom)
print("'spans up to 3 bars' reproduced under counting (A):", verdict_A)
