"""Independent melodic audit of out_woven_B.json.

Law (melodic dimension only):
- Contiguous same-voice moves allowed (signed semitones):
  0 (repeat), +-1, +-2 (seconds), +-3, +-4 (thirds), +-5 (P4), +-7 (P5),
  +8 ASC only (m6), +9 ASC only (M6), +-12 (P8). Everything else = violation.
- A rest between notes (any gap: next onset > prev onset + prev duration)
  exempts the joint; only contiguous joints are judged.
- Compass: v0 57-84, v1 52-81, v2 45-74, v3 33-67 (inclusive).
"""
import json
from collections import Counter
from fractions import Fraction

PATH = (
    "C:/Users/Momo/AppData/Local/Temp/claude/"
    "D--projects-Barok-barok-source-serenda/"
    "797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave/out_woven_B.json"
)

COMPASS = {0: (57, 84), 1: (52, 81), 2: (45, 74), 3: (33, 67)}
ALLOWED = {0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 7, -7, 8, 9, 12, -12}
BAR = Fraction(3, 4)


def bar_beat(onset: Fraction) -> str:
    bar = onset // BAR + 1
    beat = (onset - (bar - 1) * BAR) / Fraction(1, 4) + 1
    return f"bar {bar} beat {beat}"


def main() -> None:
    with open(PATH, encoding="utf-8") as fh:
        data = json.load(fh)

    voices: dict[int, list[tuple[Fraction, Fraction, str, int, str]]] = {
        0: [], 1: [], 2: [], 3: []
    }
    for onset_s, dur_s, name, midi, voice, prov in data["notes"]:
        onset = Fraction(onset_s)
        dur = Fraction(dur_s)
        assert dur > 0, f"non-positive duration {dur_s} at {onset_s} v{voice}"
        voices[voice].append((onset, dur, name, midi, prov))

    violations: list[dict] = []
    hist: Counter[int] = Counter()
    sixths: list[dict] = []
    total_joints = 0
    exempt_joints = 0

    for v, rows in sorted(voices.items()):
        rows.sort(key=lambda r: r[0])
        lo, hi = COMPASS[v]
        # overlap sanity + compass
        for i, (onset, dur, name, midi, prov) in enumerate(rows):
            if not (lo <= midi <= hi):
                violations.append({
                    "where": f"v{v} {bar_beat(onset)} (onset {onset})",
                    "what": "compass",
                    "evidence": (
                        f"{name} midi {midi} outside v{v} compass "
                        f"[{lo},{hi}] ({prov})"
                    ),
                })
            if i > 0:
                p_on, p_dur = rows[i - 1][0], rows[i - 1][1]
                assert onset >= p_on + p_dur, (
                    f"v{v} overlap at onset {onset}: prev ends {p_on + p_dur}"
                )
        # joints
        for i in range(1, len(rows)):
            p_on, p_dur, p_name, p_midi, p_prov = rows[i - 1]
            onset, dur, name, midi, prov = rows[i]
            if onset > p_on + p_dur:
                exempt_joints += 1
                continue  # rest between notes: joint exempt
            total_joints += 1
            delta = midi - p_midi
            hist[delta] += 1
            if abs(delta) in (8, 9):
                sixths.append({
                    "voice": v,
                    "where": bar_beat(onset),
                    "delta": delta,
                    "move": f"{p_name}->{name}",
                })
            if delta not in ALLOWED:
                violations.append({
                    "where": f"v{v} {bar_beat(onset)} (onset {onset})",
                    "what": "illegal melodic interval",
                    "evidence": (
                        f"{p_name}({p_midi})->{name}({midi}) = "
                        f"{delta:+d} semitones, contiguous "
                        f"({p_prov} -> {prov})"
                    ),
                })

    print(json.dumps({
        "note_counts": {f"v{v}": len(r) for v, r in sorted(voices.items())},
        "contiguous_joints": total_joints,
        "rest_exempt_joints": exempt_joints,
        "signed_semitone_histogram": {
            str(k): hist[k] for k in sorted(hist)
        },
        "sixths": sixths,
        "violations": violations,
    }, indent=1))


main()
