"""Independent melodic-dimension audit of out_woven_A.json.

Law audited (melodic only):
  - Contiguous same-voice intervals allowed: repeat, m2/M2, m3/M3, P4, P5,
    m6 UP, M6 UP, P8.  Everything else (tritones, 7ths, >P8, descending 6ths)
    is a violation.  A rest between the two notes exempts the joint.
  - Compass (midi, inclusive): v0 57-84, v1 50-77, v2 36-67.

Written from scratch; imports nothing from the directory's other checkers.
"""
from __future__ import annotations

import json
from fractions import Fraction
from typing import Optional

SURFACE = (
    "C:/Users/Momo/AppData/Local/Temp/claude/"
    "D--projects-Barok-barok-source-serenda/"
    "797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave/out_woven_A.json"
)

COMPASS = {0: (57, 84), 1: (50, 77), 2: (36, 67)}
VOICE_NAME = {0: "treble", 1: "inner", 2: "bass"}

# Allowed signed semitone deltas (semitone reading of the law).
ALLOWED_DELTAS = {0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 7, -7, 8, 9, 12, -12}

LETTER_STEP = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}
LETTER_SEMI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def parse_spelled(name: str) -> tuple[int, int]:
    """Return (diatonic_index, midi) computed from a spelled name like 'G#4'."""
    letter = name[0].upper()
    assert letter in LETTER_STEP, f"bad letter in spelled name {name!r}"
    rest = name[1:]
    acc = 0
    i = 0
    while i < len(rest) and rest[i] in "#bx":
        acc += {"#": 1, "b": -1, "x": 2}[rest[i]]
        i += 1
    octave = int(rest[i:])
    diatonic = octave * 7 + LETTER_STEP[letter]
    midi = (octave + 1) * 12 + LETTER_SEMI[letter] + acc
    return diatonic, midi


def bar_beat(onset: Fraction) -> str:
    """1-based bar + 1-based quarter-note beat position string."""
    bar = int(onset) + 1
    within = onset - int(onset)
    beat = within * 4 + 1  # quarter-note beats, 1-based
    return f"bar {bar} beat {float(beat):g}"


def interval_name(delta: int, dia: Optional[int]) -> str:
    """Human name for a signed semitone delta with optional diatonic size."""
    direction = "up" if delta > 0 else ("down" if delta < 0 else "")
    a = abs(delta)
    semi_names = {
        0: "repeat/unison", 1: "m2", 2: "M2", 3: "m3", 4: "M3", 5: "P4",
        6: "tritone", 7: "P5", 8: "m6", 9: "M6", 10: "m7", 11: "M7", 12: "P8",
    }
    base = semi_names.get(a, f"{a} semitones (> P8)")
    size = "" if dia is None else f", diatonic size {abs(dia) + 1}"
    return f"{base} {direction} ({delta:+d} semitones{size})".strip()


def main() -> None:
    with open(SURFACE, encoding="utf-8") as fh:
        data = json.load(fh)

    rows = data["notes"]
    notes = []
    for r in rows:
        onset = Fraction(r[0])
        dur = Fraction(r[1])
        name = r[2]
        midi = int(r[3])
        voice = int(r[4])
        prov = r[5]
        notes.append((onset, dur, name, midi, voice, prov))

    violations: list[dict] = []
    anomalies: list[str] = []

    # --- data sanity: spelled name vs midi -------------------------------
    for onset, dur, name, midi, voice, prov in notes:
        _, spelled_midi = parse_spelled(name)
        if spelled_midi != midi:
            anomalies.append(
                f"{bar_beat(onset)} v{voice} {prov}: spelled {name} -> midi "
                f"{spelled_midi} but row says {midi}"
            )

    # --- compass ---------------------------------------------------------
    for onset, dur, name, midi, voice, prov in notes:
        lo, hi = COMPASS[voice]
        if not (lo <= midi <= hi):
            violations.append({
                "where": f"{bar_beat(onset)}, voice {voice} ({VOICE_NAME[voice]}), {prov}",
                "what": "compass violation",
                "evidence": (
                    f"{name} (midi {midi}) outside v{voice} compass "
                    f"[{lo}, {hi}]"
                ),
            })

    # --- melodic joints --------------------------------------------------
    by_voice: dict[int, list] = {0: [], 1: [], 2: []}
    for n in notes:
        by_voice[n[4]].append(n)
    for v, vn in by_voice.items():
        vn.sort(key=lambda n: n[0])
        for i in range(len(vn) - 1):
            o1, d1, name1, m1, _, p1 = vn[i]
            o2, d2, name2, m2, _, p2 = vn[i + 1]
            end1 = o1 + d1
            if end1 < o2:
                continue  # rest between: joint exempt entirely
            if end1 > o2:
                anomalies.append(
                    f"v{v}: overlap within voice at {bar_beat(o2)} "
                    f"({p1} ends {end1} after {p2} starts {o2}) - treated as contiguous"
                )
            delta = m2 - m1
            dia1, _ = parse_spelled(name1)
            dia2, _ = parse_spelled(name2)
            dia = dia2 - dia1
            semi_ok = delta in ALLOWED_DELTAS
            # name-based cross-check (spelled generic size consistent with the
            # allowed interval names):
            size = abs(dia) + 1
            name_ok = False
            a = abs(delta)
            if delta == 0:
                name_ok = size == 1
            elif a in (1, 2):
                name_ok = size == 2
            elif a in (3, 4):
                name_ok = size == 3
            elif a == 5:
                name_ok = size == 4
            elif a == 7:
                name_ok = size == 5
            elif delta in (8, 9):
                name_ok = size == 6
            elif a == 12:
                name_ok = size == 8
            if not semi_ok:
                violations.append({
                    "where": (
                        f"{bar_beat(o1)} -> {bar_beat(o2)}, voice {v} "
                        f"({VOICE_NAME[v]}), {p1} -> {p2}"
                    ),
                    "what": "illegal melodic interval",
                    "evidence": (
                        f"{name1} (midi {m1}) -> {name2} (midi {m2}): "
                        f"{interval_name(delta, dia)}; not in the allowed set "
                        "(repeat, m2/M2, m3/M3, P4, P5, m6 up, M6 up, P8); "
                        "no intervening rest"
                    ),
                })
            elif not name_ok:
                anomalies.append(
                    f"v{v} {bar_beat(o1)}: {name1}->{name2} is {delta:+d} semis "
                    f"but spelled generic size {size} (augmented/diminished "
                    "spelling; semitone-legal)"
                )

    report = {
        "dimension": "melodic",
        "surface": SURFACE,
        "note_count": len(notes),
        "joint_counts": {str(v): max(0, len(by_voice[v]) - 1) for v in by_voice},
        "violations": violations,
        "anomalies": anomalies,
    }
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
