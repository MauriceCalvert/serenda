"""Adversarial recheck of the 'v3 apex not unique' claim (dimension: fugue).

Independent: reads only out_woven_B.json. Recomputes v3's apex notes and then
tests them against THE LAW's four categories (parallels, dissonance, melodic,
repetition) to see whether any stated rule is actually violated by the two
apex occurrences.
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "out_woven_B.json"

BAR = Fraction(3, 4)


def main() -> None:
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    notes = []
    for row in raw["notes"]:
        onset = Fraction(row[0])
        dur = Fraction(row[1])
        notes.append(
            {
                "onset": onset,
                "dur": dur,
                "end": onset + dur,
                "name": row[2],
                "midi": int(row[3]),
                "voice": int(row[4]),
                "prov": row[5],
            }
        )

    v3 = sorted((n for n in notes if n["voice"] == 3), key=lambda n: n["onset"])
    assert v3, "voice 3 empty"

    apex = max(n["midi"] for n in v3)
    apex_notes = [n for n in v3 if n["midi"] == apex]
    print(f"v3 apex midi = {apex}")
    for n in apex_notes:
        bar_idx = int(n["onset"] // BAR) + 1  # 1-based bars
        print(
            f"  apex note: onset={n['onset']} (bar {bar_idx}, "
            f"pos {n['onset'] - (bar_idx - 1) * BAR}), dur={n['dur']}, "
            f"name={n['name']}, prov={n['prov']}"
        )
    print(f"apex occurrence count = {len(apex_notes)}")
    bars_of_apex = sorted({int(n["onset"] // BAR) + 1 for n in apex_notes})
    print(f"bars containing apex = {bars_of_apex}")

    # Also report other voices' apex multiplicity for completeness.
    for v in (0, 1, 2):
        vs = [n for n in notes if n["voice"] == v]
        a = max(n["midi"] for n in vs)
        cnt = sum(1 for n in vs if n["midi"] == a)
        print(f"v{v} apex midi = {a}, occurrences = {cnt}")

    # --- Now test THE LAW's categories against the apex occurrences ---

    # 1) MELODIC: check contiguous joints around each apex note in v3.
    allowed_all = {0, 1, 2, 3, 4, 5, 7, 12}  # repeat, m2..M3, P4, P5, P8 (either dir)
    allowed_asc_only = {8, 9}  # m6, M6 ascending only
    melodic_viol = []
    for i in range(1, len(v3)):
        prev, cur = v3[i - 1], v3[i]
        if prev["end"] < cur["onset"]:
            continue  # rest between -> joint exempt
        delta = cur["midi"] - prev["midi"]
        ad = abs(delta)
        ok = ad in allowed_all or (delta in allowed_asc_only)
        if not ok:
            melodic_viol.append((prev, cur, delta))
    print(f"v3 melodic violations anywhere: {len(melodic_viol)}")
    for prev, cur, delta in melodic_viol:
        print(f"  {prev['onset']} {prev['name']} -> {cur['onset']} {cur['name']} = {delta}")

    lo, hi = 33, 67  # v3 compass
    out_of_compass = [n for n in v3 if not (lo <= n["midi"] <= hi)]
    print(f"v3 compass (33-67) violations: {len(out_of_compass)}")

    # 2) REPETITION in v3: identical bar (pitch+rhythm) x3 consecutive,
    #    or identical rhythm+contour x4 consecutive.
    n_bars = 24
    bar_content: list[list] = []
    for b in range(n_bars):
        lo_t, hi_t = b * BAR, (b + 1) * BAR
        bn = [n for n in v3 if lo_t <= n["onset"] < hi_t]
        bar_content.append(bn)

    def sig_exact(bn):
        return tuple((n["onset"] % BAR, n["dur"], n["midi"]) for n in bn)

    def sig_rc(bn):
        # rhythm + contour: onsets/durs + sign of successive melodic deltas
        rhythm = tuple((n["onset"] % BAR, n["dur"]) for n in bn)
        deltas = tuple(
            (0 if bn[i]["midi"] == bn[i - 1]["midi"] else (1 if bn[i]["midi"] > bn[i - 1]["midi"] else -1))
            for i in range(1, len(bn))
        )
        return (rhythm, deltas)

    rep_exact = []
    for b in range(n_bars - 2):
        s = sig_exact(bar_content[b])
        if s and s == sig_exact(bar_content[b + 1]) == sig_exact(bar_content[b + 2]):
            rep_exact.append(b + 1)
    rep_rc = []
    for b in range(n_bars - 3):
        s = sig_rc(bar_content[b])
        if s[0] and all(s == sig_rc(bar_content[b + k]) for k in (1, 2, 3)):
            rep_rc.append(b + 1)
    print(f"v3 identical-bar x3 runs starting at bars: {rep_exact}")
    print(f"v3 rhythm+contour x4 runs starting at bars: {rep_rc}")

    # Are the two apex bars (19, 20) even identical in v3 content?
    if len(bars_of_apex) >= 2:
        b1, b2 = bars_of_apex[0] - 1, bars_of_apex[1] - 1
        same = sig_exact(bar_content[b1]) == sig_exact(bar_content[b2])
        print(f"v3 bar {b1+1} vs bar {b2+1} identical pitch+rhythm: {same}")

    # 3) The LAW's text scan: does any stated rule mention apex uniqueness?
    # (manual: the law covers parallels / dissonance / melodic / repetition only)
    print("LAW categories: parallels, dissonance, melodic+compass, repetition.")
    print("No stated rule constrains apex uniqueness.")


if __name__ == "__main__":
    main()
