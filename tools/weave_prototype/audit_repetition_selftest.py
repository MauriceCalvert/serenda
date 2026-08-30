import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import audit_repetition as A

# --- falsifiability: planted identical-bar 3x must be caught ---
bar = [(F(0), F(1, 4), 60), (F(1, 4), F(1, 4), 62)]
sigs = [A.exact_signature(bar)] * 3 + [("x",)]
assert any(ln >= 3 for _, ln in A.runs(sigs)), "identical-bar 3x NOT caught"


def transpose(b, k):
    return [(o, d, m + k) for o, d, m in b]


# --- planted transposed contour 4x must be caught by contour, not exact ---
bars = [bar, transpose(bar, 2), transpose(bar, 4), transpose(bar, 5)]
csigs = [A.contour_signature(b) for b in bars]
esigs = [A.exact_signature(b) for b in bars]
assert max(ln for _, ln in A.runs(csigs)) == 4, "contour 4x NOT caught"
assert max(ln for _, ln in A.runs(esigs)) == 1, "transposed wrongly counted identical"

# --- rhythm-same but contour-different must NOT chain ---
bent = [(F(0), F(1, 4), 60), (F(1, 4), F(1, 4), 65)]
csigs2 = [A.contour_signature(bar), A.contour_signature(bent)]
assert max(ln for _, ln in A.runs(csigs2)) == 1, "different contour wrongly chained"
print("falsifiability OK")

# --- locate every contour run >= 2 on the real surface, all voices ---
notes = A.load_notes()
for voice in range(3):
    vb = A.bars_for_voice(notes, voice)
    cs = [A.contour_signature(b) for b in vb]
    es = [A.exact_signature(b) for b in vb]
    for i, b in enumerate(vb):
        if not b:
            cs[i] = ("EMPTY", i)
            es[i] = ("EMPTY", i)
    for st, ln in A.runs(cs):
        if ln >= 2 and vb[st]:
            print(f"v{voice} contour run bars {st+1}-{st+ln} len {ln}")
            print("   rhythm:", [(str(o), str(d)) for o, d, _ in vb[st]])
            print("   pitches per bar:", [[m for _, _, m in vb[st + k]] for k in range(ln)])
    for st, ln in A.runs(es):
        if ln >= 2 and vb[st]:
            print(f"v{voice} EXACT run bars {st+1}-{st+ln} len {ln}")
print("notes per voice:", Counter(v for *_, v in notes))
print("total notes:", len(notes))
