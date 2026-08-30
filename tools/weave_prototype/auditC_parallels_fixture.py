"""Falsifiability fixtures + near-miss dump for auditC_parallels.

Fixtures the checker MUST flag: naked parallel P5, parallel P8, compound P5 (P12),
parallel unisons. Fixtures it MUST pass: stationary voice, class change (P5->P8),
rest reset, d6 spelled 7-semitone pair (not a letter fifth), parallel fourths.
Then a near-miss scan on the real surface: every successive same-perfect-class
moment pair and which legalising clause applied.
"""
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
spec.loader.exec_module(auditc)  # runs main() too; ignore its output above
Note = auditc.Note
sounding = auditc.sounding
continuous = auditc.continuous
perfect_class = auditc.perfect_class


def check_pair(rows_a: list, rows_b: list) -> int:
    na = sorted((Note(r) for r in rows_a), key=lambda n: n.onset)
    nb = sorted((Note(r) for r in rows_b), key=lambda n: n.onset)
    onsets = sorted({n.onset for n in na} | {n.onset for n in nb})
    moments = []
    for t in onsets:
        sa, sb = sounding(na, t), sounding(nb, t)
        if sa is None or sb is None:
            continue
        if sa.onset != t and sb.onset != t:
            continue
        moments.append((t, sa, sb))
    count = 0
    for (t1, a1, b1), (t2, a2, b2) in zip(moments, moments[1:]):
        c1, c2 = perfect_class(a1, b1), perfect_class(a2, b2)
        if c1 is None or c2 is None or c1 != c2:
            continue
        if a1.midi == a2.midi or b1.midi == b2.midi:
            continue
        if not continuous(na, t1, t2) or not continuous(nb, t1, t2):
            continue
        count += 1
    return count


def row(onset: str, dur: str, name: str, midi: int, voice: int) -> list:
    return [onset, dur, name, midi, voice, "fix"]


def expect(label: str, got: int, want_nonzero: bool) -> None:
    ok = (got > 0) == want_nonzero
    print(f"{'PASS' if ok else 'FAIL'} {label}: {got} violation(s)")
    assert ok, label


# MUST FLAG
expect("naked parallel P5 C-G -> D-A",
       check_pair([row("0", "1/4", "G4", 67, 0), row("1/4", "1/4", "A4", 69, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "D4", 62, 1)]),
       True)
expect("parallel P8 C-C -> D-D",
       check_pair([row("0", "1/4", "C5", 72, 0), row("1/4", "1/4", "D5", 74, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "D4", 62, 1)]),
       True)
expect("compound P5->P12 counts as same class",
       check_pair([row("0", "1/4", "G4", 67, 0), row("1/4", "1/4", "A5", 81, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "D4", 62, 1)]),
       True)
expect("parallel unisons",
       check_pair([row("0", "1/4", "C4", 60, 0), row("1/4", "1/4", "D4", 62, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "D4", 62, 1)]),
       True)
expect("parallel P5 with only one voice attacking at 2nd moment (sustain+attack)",
       check_pair([row("0", "1/4", "G4", 67, 0), row("1/4", "1/2", "A4", 69, 0)],
                  [row("0", "1/2", "C4", 60, 1), row("1/2", "1/4", "D4", 62, 1)]),
       False)  # v0 stationary at t=1/2 vs t=1/4 moment? A4 held: stationary -> legal
expect("parallel P5 across an intervening non-perfect moment (chain broken by class change)",
       check_pair([row("0", "1/8", "G4", 67, 0), row("1/8", "1/8", "F4", 65, 0),
                   row("1/4", "1/8", "A4", 69, 0)],
                  [row("0", "3/8", "C4", 60, 1)]),
       False)  # bass stationary anyway

# MUST PASS (legal)
expect("stationary upper voice C-G -> C over D (5th to ... )",
       check_pair([row("0", "1/4", "G4", 67, 0), row("1/4", "1/4", "G4", 67, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "C4", 60, 1)]),
       False)
expect("class change P5 -> P8",
       check_pair([row("0", "1/4", "G4", 67, 0), row("1/4", "1/4", "D5", 74, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "D4", 62, 1)]),
       False)
expect("rest reset between the two fifths",
       check_pair([row("0", "1/8", "G4", 67, 0), row("1/4", "1/4", "A4", 69, 0)],
                  [row("0", "1/8", "C4", 60, 1), row("1/4", "1/4", "D4", 62, 1)]),
       False)
expect("7 semitones spelled as d6 (C-Ab..? use B#-G: not letter fifth)",
       check_pair([row("0", "1/4", "G4", 67, 0), row("1/4", "1/4", "Ab4", 68, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "C#4", 61, 1)]),
       False)  # C#->Ab letter distance (C=0 -> A=5) is a sixth, so NOT P5-class: legal
expect("parallel perfect fourths are legal in this law",
       check_pair([row("0", "1/4", "F4", 65, 0), row("1/4", "1/4", "G4", 67, 0)],
                  [row("0", "1/4", "C4", 60, 1), row("1/4", "1/4", "D4", 62, 1)]),
       False)

print()
print("=== near-miss scan on real surface ===")
SRC = auditc.SRC
with open(SRC, encoding="utf-8") as fh:
    data = json.load(fh)
all_notes = [Note(r) for r in data["notes"]]
by_voice = {0: [], 1: [], 2: []}
for n in all_notes:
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
    for (t1, a1, b1), (t2, a2, b2) in zip(moments, moments[1:]):
        c1, c2 = perfect_class(a1, b1), perfect_class(a2, b2)
        if c1 is None or c2 is None or c1 != c2:
            continue
        reasons = []
        if a1.midi == a2.midi:
            reasons.append(f"v{va} stationary")
        if b1.midi == b2.midi:
            reasons.append(f"v{vb} stationary")
        if not continuous(na, t1, t2):
            reasons.append(f"rest reset v{va}")
        if not continuous(nb, t1, t2):
            reasons.append(f"rest reset v{vb}")
        bar1 = int(t1 // Fraction(3, 4)) + 1
        bar2 = int(t2 // Fraction(3, 4)) + 1
        verdict = "LEGAL(" + ",".join(reasons) + ")" if reasons else "VIOLATION"
        print(f"v{va}-v{vb} {c1}->{c2} bar{bar1}@{t1} {a1.name}/{b1.name} -> "
              f"bar{bar2}@{t2} {a2.name}/{b2.name}  {verdict}")
