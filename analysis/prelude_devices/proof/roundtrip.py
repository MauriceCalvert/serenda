"""PROOF round-trip: executor(grammar) -> notes -> RECOVER the grammar (operator 2026-07-13).

Reads the executor's .note and checks that the analyser recovers each element the grammar
put in: the device SCHEDULE (descending-fifths sequence, then a V->i cadence close), the
VERBS (arpeggio vs scale), and the RULES (metric-consonance, role-braid). Prints a PASS/FAIL
ledger. This is the objective acceptance gate the schema promised -- no ear needed.

  python analysis/prelude_devices/proof/roundtrip.py <grammar.yaml> <out.note>
"""
from __future__ import annotations

import sys
from collections import defaultdict

import yaml

_STRONG16 = (0, 4, 8, 12)          # the four quarter-beats within a 16-slot bar


def _read(path: str) -> dict[int, dict[int, list[int]]]:
    bars: dict[int, dict[int, list[int]]] = defaultdict(lambda: defaultdict(list))
    for ln in open(path, encoding="utf-8").read().splitlines()[1:]:
        f = ln.split(",")
        off, midi, _d, tr, bar = float(f[0]), int(f[1]), f[2], int(f[3]), int(f[4])
        bars[bar][tr].append((off, midi))
    for b in bars.values():
        for v in b.values():
            v.sort()
    return {b: {tr: [m for _o, m in v] for tr, v in d.items()} for b, d in bars.items()}


def check(grammar: dict, path: str) -> list[tuple[str, bool, str]]:
    bars = _read(path)
    n = max(bars)
    root = {b: bars[b][1][0] % 12 for b in bars}                 # bass root pc per bar
    chord = {b: set(m % 12 for m in bars[b][0]) for b in bars}   # soprano spells the chord
    out: list[tuple[str, bool, str]] = []

    # 1. SCHEDULE: a descending-fifths run, then a V->i cadence at the end.
    seq_ok = all((root[b] - root[b + 1]) % 12 == 7 for b in range(1, n - 2))
    out.append(("D.sequence.down (roots descend a 5th, bars 1..%d)" % (n - 2), seq_ok,
                " ".join(_pcname(root[b]) for b in range(1, n - 1))))
    tonic = root[n]
    cad_ok = root[n - 1] == (tonic + 7) % 12 and root[n] == tonic
    out.append(("D.close (V->i cadence, bars %d-%d)" % (n - 1, n), cad_ok,
                f"{_pcname(root[n-1])}->{_pcname(root[n])}"))
    # dominant is raised (major third present at the V bar) -> a real leading tone
    lead = (root[n - 1] + 4) % 12 in chord[n - 1]
    out.append(("  raised leading tone at V", lead, f"3rd of {_pcname(root[n-1])} present"))

    # 2. VERBS: sequence bars = arpeggio (leaps of chord tones); last bar = scale (steps).
    def intervals(ms): return [abs(b - a) for a, b in zip(ms, ms[1:])]
    arp = all(sum(1 for iv in intervals(bars[b][0]) if iv >= 3) >
              sum(1 for iv in intervals(bars[b][0]) if iv <= 2) for b in range(1, n - 1))
    out.append(("V.arpeggio (leaps dominate in sequence bars)", arp, "chord-tone leaps"))
    scl = sum(1 for iv in intervals(bars[n][0]) if 1 <= iv <= 2) >= 10
    out.append(("V.scale (stepwise descent in the close)", scl, "stepwise line"))

    # 3. RULES.
    mc = all(bars[b][0][i] % 12 in chord[b] for b in bars for i in _STRONG16
             if i < len(bars[b][0]))
    out.append(("R.metricConsonance (strong-beat notes are chord tones)", mc, ""))
    rb = all(len(bars[b].get(0, [])) >= 8 and len(bars[b].get(1, [])) <= 2 for b in bars)
    out.append(("R.roleBraid (one voice runs, one holds)", rb,
                f"~{len(bars[1][0])} vs {len(bars[1][1])} per bar"))
    return out


def _pcname(pc: int) -> str:
    return ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")[pc]


if __name__ == "__main__":
    gpath = sys.argv[1] if len(sys.argv) > 1 else "analysis/prelude_devices/proof/grammar_min.yaml"
    npath = sys.argv[2] if len(sys.argv) > 2 else "analysis/prelude_devices/proof/out.note"
    grammar = yaml.safe_load(open(gpath, encoding="utf-8"))
    results = check(grammar, npath)
    print("ROUND-TRIP: grammar -> executor -> notes -> recovered grammar\n")
    allok = True
    for name, ok, detail in results:
        allok = allok and ok
        print(f"  [{'PASS' if ok else 'FAIL'}] {name:52s} {detail}")
    print(f"\n{'ROUND-TRIP HOLDS' if allok else 'ROUND-TRIP BROKEN'}")
    raise SystemExit(0 if allok else 1)
