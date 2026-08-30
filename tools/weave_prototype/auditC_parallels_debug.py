"""Debug companion: prove the parallels audit machinery engages on this surface."""
from __future__ import annotations

import json
from fractions import Fraction

import importlib.util

SPEC = importlib.util.spec_from_file_location(
    "auditC_parallels",
    r"C:\Users\Momo\AppData\Local\Temp\claude"
    r"\D--projects-Barok-barok-source-serenda"
    r"\797074b0-6ede-4077-b7bc-3c7bdca9e646\scratchpad\weave\auditC_parallels.py")
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


def main() -> None:
    voices = mod.load_notes()
    report = {}
    exonerated = []
    for va, vb in ((0, 1), (0, 2), (1, 2)):
        na, nb = voices[va], voices[vb]
        attack_times = sorted({n.onset for n in na} | {n.onset for n in nb})
        moments = []
        for t in attack_times:
            a = mod.sounding(na, t)
            b = mod.sounding(nb, t)
            if a is None or b is None:
                continue
            moments.append((t, a, b))
        n_perfect = sum(1 for (_, a, b) in moments if mod.perfect_class(a, b))
        report[f"v{va}-v{vb}"] = {"moments": len(moments), "perfect_sonorities": n_perfect}
        for (t1, a1, b1), (t2, a2, b2) in zip(moments, moments[1:]):
            c1 = mod.perfect_class(a1, b1)
            c2 = mod.perfect_class(a2, b2)
            if c1 is None or c2 is None or c1 != c2:
                continue
            reasons = []
            if not mod.sounds_throughout(na, t1, t2):
                reasons.append(f"rest in v{va}")
            if not mod.sounds_throughout(nb, t1, t2):
                reasons.append(f"rest in v{vb}")
            if a1.midi == a2.midi:
                reasons.append(f"v{va} stationary")
            if b1.midi == b2.midi:
                reasons.append(f"v{vb} stationary")
            exonerated.append({
                "pair": f"v{va}-v{vb}", "class": c1,
                "bar": mod.bar_of(t1), "t1": str(t1), "t2": str(t2),
                "s1": f"{a1.name}/{b1.name}", "s2": f"{a2.name}/{b2.name}",
                "legal_because": reasons if reasons else ["<NONE - WOULD BE VIOLATION>"],
            })
    print(json.dumps({"pair_stats": report, "same_class_successions": exonerated},
                     indent=1))


if __name__ == "__main__":
    main()
