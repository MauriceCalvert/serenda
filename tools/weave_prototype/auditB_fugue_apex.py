import json
from fractions import Fraction
from pathlib import Path
p = Path(__file__).parent / "out_woven_B.json"
raw = json.loads(p.read_text())
BAR = Fraction(3, 4)
for r in raw["notes"]:
    on, dur, name, midi, v, prov = Fraction(r[0]), Fraction(r[1]), r[2], r[3], r[4], r[5]
    if v == 3 and midi == 55:
        print(f"v3 {name} midi55 onset {on} bar {float(on/BAR)+1:.3f} dur {dur} prov {prov}")
