"""Diagnostic: list every perfect-class moment per pair with neighbour classes,
to confirm the zero-violation result is not vacuous."""
from __future__ import annotations

import json
from fractions import Fraction
import importlib.util

spec = importlib.util.spec_from_file_location(
    "auditc",
    "C:/Users/Momo/AppData/Local/Temp/claude/"
    "D--projects-Barok-barok-source-serenda/"
    "797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave/auditC_parallels.py",
)
auditc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(auditc)
Note, sounding, perfect_class = auditc.Note, auditc.sounding, auditc.perfect_class

with open(auditc.SRC, encoding="utf-8") as fh:
    data = json.load(fh)
by_voice = {0: [], 1: [], 2: []}
for r in data["notes"]:
    n = Note(r)
    by_voice[n.voice].append(n)
for v in by_voice:
    by_voice[v].sort(key=lambda n: n.onset)

for va, vb in ((0, 1), (0, 2), (1, 2)):
    na, nb = by_voice[va], by_voice[vb]
    onsets = sorted({n.onset for n in na} | {n.onset for n in nb})
    moments = []
    for t in onsets:
        sa, sb = sounding(na, t), sounding(nb, t)
        if sa is None or sb is None:
            continue
        if sa.onset != t and sb.onset != t:
            continue
        moments.append((t, sa, sb))
    classes = [perfect_class(a, b) for _, a, b in moments]
    n_perf = sum(1 for c in classes if c)
    print(f"--- pair v{va}-v{vb}: {len(moments)} moments, {n_perf} perfect-class ---")
    for i, ((t, a, b), c) in enumerate(zip(moments, classes)):
        if c is None:
            continue
        prev_c = classes[i - 1] if i > 0 else "(start)"
        next_c = classes[i + 1] if i + 1 < len(classes) else "(end)"
        bar = int(t // Fraction(3, 4)) + 1
        print(f"  bar{bar}@{t}: {a.name}({a.midi})/{b.name}({b.midi}) = {c}"
              f"   prev={prev_c} next={next_c}")
