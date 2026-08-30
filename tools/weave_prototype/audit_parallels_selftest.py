"""Falsifiability check for audit_parallels: planted parallels MUST be caught,
legal cases MUST pass. Runs the same module against fixture JSON files."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
PY = sys.executable
AUDIT = HERE / "audit_parallels.py"


def run_fixture(name: str, notes: list) -> int:
    fx = HERE / f"fixture_{name}.json"
    fx.write_text(json.dumps({"notes": notes}), encoding="utf-8")
    src = AUDIT.read_text(encoding="utf-8")
    patched = src.replace('HERE / "out_woven_A.json"', f'HERE / "fixture_{name}.json"')
    script = HERE / f"audit_fx_{name}.py"
    script.write_text(patched, encoding="utf-8")
    out = subprocess.run([PY, str(script)], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["violation_count"]


def note(on, dur, name, midi, voice):
    return [on, dur, name, midi, voice, "fx"]


# voice 2 present but silent-irrelevant far away (checker requires voices {0,1,2})
BASS = [note("0", "4", "C2", 36, 2)]

# 1. parallel fifths: C4-G4 -> D4-A4, both attack, both move => 1 violation
fifths = BASS + [
    note("0", "1/4", "G4", 67, 0), note("1/4", "1/4", "A4", 69, 0),
    note("0", "1/4", "C4", 60, 1), note("1/4", "1/4", "D4", 62, 1),
]
# 2. parallel octaves: C4-C5 -> D4-D5 => 1 violation
octaves = BASS + [
    note("0", "1/4", "C5", 72, 0), note("1/4", "1/4", "D5", 74, 0),
    note("0", "1/4", "C4", 60, 1), note("1/4", "1/4", "D4", 62, 1),
]
# 3. one voice stationary: C4-G4 -> C4-G4 (re-attacked) => legal
station = BASS + [
    note("0", "1/4", "G4", 67, 0), note("1/4", "1/4", "G4", 67, 0),
    note("0", "1/2", "C4", 60, 1),
]
# 4. rest resets chain: C4-G4, rest in v0, then D4-A4 => legal
restreset = BASS + [
    note("0", "1/4", "G4", 67, 0), note("1/2", "1/4", "A4", 69, 0),
    note("0", "1/4", "C4", 60, 1), note("1/4", "1/4", "C4", 60, 1),
    note("1/2", "1/4", "D4", 62, 1),
]
# 5. different classes: P8 then P5 => legal
mixed = BASS + [
    note("0", "1/4", "C5", 72, 0), note("1/4", "1/4", "A4", 69, 0),
    note("0", "1/4", "C4", 60, 1), note("1/4", "1/4", "D4", 62, 1),
]
# 6. diminished-6th spelled 7 semis (G#4 -> Eb5 is d6, 7 semis, letter dist 5) then
#    true P5: NOT same class pair => legal (P5 needs diatonic 5th)
dim6 = BASS + [
    note("0", "1/4", "Eb5", 75, 0), note("1/4", "1/4", "A4", 69, 0),
    note("0", "1/4", "G#4", 68, 1), note("1/4", "1/4", "D4", 62, 1),
]
# 7. compound parallel 12ths: C4-G5 -> D4-A5 => violation (mod-12 class)
twelfths = BASS + [
    note("0", "1/4", "G5", 79, 0), note("1/4", "1/4", "A5", 81, 0),
    note("0", "1/4", "C4", 60, 1), note("1/4", "1/4", "D4", 62, 1),
]
# 8. sustained-vs-attack fifths: v1 holds C4, v0 G4->A4 while v1 later moves —
#    moment pairs: (G4,C4) -> (A4,C4): v1 stationary => legal
sustain = BASS + [
    note("0", "1/4", "G4", 67, 0), note("1/4", "1/4", "A4", 69, 0),
    note("0", "1/2", "C4", 60, 1),
]

cases = {
    "fifths": (fifths, 1), "octaves": (octaves, 1), "station": (station, 0),
    "restreset": (restreset, 0), "mixed": (mixed, 0), "dim6": (dim6, 0),
    "twelfths": (twelfths, 1), "sustain": (sustain, 0),
}
failed = []
for name, (notes, want) in cases.items():
    got = run_fixture(name, notes)
    status = "ok" if got == want else "FAIL"
    if got != want:
        failed.append(name)
    print(f"{name}: want {want} got {got} [{status}]")
assert not failed, f"selftest failures: {failed}"
print("ALL SELFTESTS PASS")
