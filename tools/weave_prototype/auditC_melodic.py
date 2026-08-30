"""Independent melodic audit of out_woven_C.json.

Dimension: melodic legality of contiguous same-voice joints + compass.
Law:
  Allowed signed semitone moves at a contiguous joint (no rest between):
    0 (repeat), +-1, +-2 (seconds), +-3, +-4 (thirds), +-5 (P4), +-7 (P5),
    +8 (m6 ASC only), +9 (M6 ASC only), +-12 (P8).
  Everything else = violation. A rest (gap > 0) between the notes exempts the joint.
  Compass (inclusive): v0 57-86, v1 52-81, v2 33-64.
"""
from __future__ import annotations

import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import List, Tuple

SRC = Path(__file__).with_name("out_woven_C.json")
BAR = Fraction(3, 4)  # one 6/8 bar in whole-note units
ALLOWED = {0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 7, -7, 8, 9, 12, -12}
COMPASS = {0: (57, 86), 1: (52, 81), 2: (33, 64)}

Note = Tuple[Fraction, Fraction, str, int, int, str]  # onset, dur, name, midi, voice, prov


def load_notes() -> List[Note]:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    notes: List[Note] = []
    for row in data["notes"]:
        onset, dur, name, midi, voice, prov = row
        notes.append((Fraction(onset), Fraction(dur), name, int(midi), int(voice), prov))
    return notes


def bar_pos(onset: Fraction) -> str:
    bar = onset // BAR + 1
    within = onset - (bar - 1) * BAR
    sixteenth = within / Fraction(1, 16)
    return f"bar {bar} (+{sixteenth} sixteenths)"


def main() -> None:
    notes = load_notes()
    by_voice: dict[int, List[Note]] = {0: [], 1: [], 2: []}
    for n in notes:
        assert n[4] in by_voice, f"unknown voice {n[4]}"
        by_voice[n[4]].append(n)
    for v in by_voice:
        by_voice[v].sort(key=lambda n: (n[0], n[3]))

    violations: List[dict] = []
    anomalies: List[str] = []
    histogram: Counter[int] = Counter()
    joint_count = 0
    rest_joint_count = 0

    # Compass
    for n in notes:
        lo, hi = COMPASS[n[4]]
        if not (lo <= n[3] <= hi):
            violations.append({
                "kind": "compass",
                "where": f"v{n[4]} {bar_pos(n[0])} onset={n[0]}",
                "what": f"{n[2]} midi={n[3]} outside v{n[4]} compass {lo}-{hi}",
                "evidence": f"prov={n[5]}",
            })

    # Melodic joints
    for v, seq in by_voice.items():
        for prev, nxt in zip(seq, seq[1:]):
            gap = nxt[0] - (prev[0] + prev[1])
            if gap > 0:
                rest_joint_count += 1
                continue  # rest exempts the joint
            if gap < 0:
                anomalies.append(
                    f"v{v}: overlap {prev[2]}@{prev[0]} dur {prev[1]} into {nxt[2]}@{nxt[0]}"
                    f" (gap {gap}) — treated as contiguous"
                )
            delta = nxt[3] - prev[3]
            histogram[delta] += 1
            joint_count += 1
            if delta in ALLOWED:
                continue
            violations.append({
                "kind": "melodic-interval",
                "where": f"v{v} {bar_pos(prev[0])} -> {bar_pos(nxt[0])}",
                "what": f"{prev[2]}({prev[3]}) -> {nxt[2]}({nxt[3]}) = {delta:+d} semitones (illegal move)",
                "evidence": f"onsets {prev[0]} -> {nxt[0]}, contiguous (gap 0); prov {prev[5]} -> {nxt[5]}",
            })

    hist_sorted = {str(k): histogram[k] for k in sorted(histogram)}
    print(json.dumps({
        "note_count": len(notes),
        "per_voice_counts": {str(v): len(seq) for v, seq in by_voice.items()},
        "contiguous_joints": joint_count,
        "rest_exempt_joints": rest_joint_count,
        "signed_semitone_histogram": hist_sorted,
        "violations": violations,
        "anomalies": anomalies,
    }, indent=1))


if __name__ == "__main__":
    main()
