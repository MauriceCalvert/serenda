"""Example A baselines: the BLOCK and the LOOP, with gate results + measurements."""
from __future__ import annotations

import json
from fractions import Fraction as F
from typing import Dict, List, Tuple

from exa_data import BANDS, CENTERS, COMPASS, KEY, LINES, METRE
from gate import check
from mine import measure
from pitch_model import Note, surface_sorted
from ops import aligned_block, seat_line

N_BARS = 16
NAMES = ["S", "CS1", "CS2"]


def _assign(perm: List[str]) -> List[Tuple[int, object, int]]:
    out = []
    for voice, nm in enumerate(perm):
        seat = seat_line(LINES[nm], KEY, BANDS[voice], CENTERS[voice])
        out.append((voice, LINES[nm], seat))
    return out


def build_block() -> List[Note]:
    assign = _assign(NAMES)
    notes: List[Note] = []
    for b in range(N_BARS):
        notes += aligned_block(assign, KEY, b * METRE.bar, f"BLOCK.b{b + 1}")
    return surface_sorted(notes)


def build_loop() -> List[Note]:
    notes: List[Note] = []
    for b in range(N_BARS):
        perm = [NAMES[(v + b) % 3] for v in range(3)]
        notes += aligned_block(_assign(perm), KEY, b * METRE.bar, f"LOOP.b{b + 1}")
    notes = surface_sorted(notes)
    # rest the notes that fault at the seams (the doc's own construction)
    for _ in range(200):
        faults = check(notes, METRE, COMPASS)
        seam = [f for f in faults if f.kind in ("bad_leap", "unprepared_dissonance",
                                                "exposed_2_7_over_sustain",
                                                "masked_resolution", "parallel_perfect")]
        if not seam:
            break
        f = seam[0]
        victims = [n for n in notes if n.on == f.t]
        assert victims, f.show(METRE)
        victim = sorted(victims, key=lambda n: (n.sp.midi != max(v.sp.midi for v in victims), n.voice))[0]
        notes = [n for n in notes if n is not victim]
    return notes


def report(tag: str, notes: List[Note]) -> Dict[str, object]:
    faults = check(notes, METRE, COMPASS)
    kinds: Dict[str, int] = {}
    for f in faults:
        kinds[f.kind] = kinds.get(f.kind, 0) + 1
    m = measure(notes, METRE, 3)
    print(f"== {tag}: {len(faults)} faults {kinds}")
    for f in faults[:8]:
        print("   ", f.show(METRE))
    keep = ["rest_pct", "rest_pct_pooled", "cell_beats_median_pooled",
            "all_attack_pct_of_all_sound", "busiest_switch_per_bar",
            "subject_tenure_spans", "support_share_pct",
            "top_pair_gap_median", "bottom_pair_gap_median", "apex_midi_bar"]
    for k in keep:
        print(f"    {k}: {m[k]}")
    return {"faults": kinds, "measure": {k: m[k] for k in m if k != "envelope_median_midi_per_bar"}}


def main() -> None:
    block = build_block()
    loop = build_loop()
    out = {"BLOCK": report("BLOCK", block), "LOOP": report("LOOP", loop)}
    with open("out_baselines.json", "w") as fh:
        json.dump(out, fh, indent=1, default=str)
    import smf
    smf.write_midi("weave_A_block.mid", block, 3, 4, 4)
    smf.write_midi("weave_A_loop.mid", loop, 3, 4, 4)


if __name__ == "__main__":
    main()
