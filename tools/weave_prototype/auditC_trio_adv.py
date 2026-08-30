"""Adversarial re-audit, dimension trio, claim (2): 'voice 2 rests < 2% of total time'.

Independent recomputation: merge each voice's sounding intervals (exact Fractions)
over the full span (16 bars x 3/4 whole-note units = 12) and report rest fractions.
"""
from __future__ import annotations

import json
from fractions import Fraction
from typing import Dict, List, Tuple

PATH = (
    "C:/Users/Momo/AppData/Local/Temp/claude/"
    "D--projects-Barok-barok-source-serenda/"
    "797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave/out_woven_C.json"
)

BAR = Fraction(3, 4)
N_BARS = 16
SPAN = BAR * N_BARS  # 12 whole-note units


def merged_sounding(intervals: List[Tuple[Fraction, Fraction]]) -> Fraction:
    intervals = sorted(intervals)
    total = Fraction(0)
    cur_lo: Fraction | None = None
    cur_hi: Fraction | None = None
    for lo, hi in intervals:
        assert hi > lo, f"empty/negative interval {lo}..{hi}"
        if cur_hi is None or lo > cur_hi:
            if cur_hi is not None:
                total += cur_hi - cur_lo  # type: ignore[operator]
            cur_lo, cur_hi = lo, hi
            continue
        if hi > cur_hi:
            cur_hi = hi
    if cur_hi is not None:
        total += cur_hi - cur_lo  # type: ignore[operator]
    return total


def main() -> None:
    with open(PATH, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    notes = data["notes"]
    by_voice: Dict[int, List[Tuple[Fraction, Fraction]]] = {}
    max_end = Fraction(0)
    for row in notes:
        onset = Fraction(row[0])
        dur = Fraction(row[1])
        voice = int(row[4])
        assert dur > 0, f"non-positive duration in row {row}"
        end = onset + dur
        max_end = max(max_end, end)
        by_voice.setdefault(voice, []).append((onset, end))

    print(f"max note end = {max_end}  (span assumed {SPAN})")
    assert max_end <= SPAN, "notes extend past the 16-bar span"

    result = {}
    for v in sorted(by_voice):
        sound = merged_sounding(by_voice[v])
        rest = SPAN - sound
        frac = rest / SPAN
        result[v] = (sound, rest, frac)
        print(
            f"v{v}: sounding={sound} ({float(sound):.4f})  rest={rest} "
            f"({float(rest):.6f})  rest_frac={frac} = {float(frac) * 100:.4f}%"
        )

    s2, r2, f2 = result[2]
    print()
    print(f"claim (2): 'v2 rests < 2% of total time'")
    print(f"v2 rest fraction = {f2} = {float(f2)*100:.4f}%  -> claim holds? {f2 < Fraction(2,100)}")
    print(f"auditor said v2 sounding = 93/8: match? {s2 == Fraction(93, 8)}")
    print(f"auditor said v2 rest = 1/32 of span: match? {f2 == Fraction(1, 32)}")
    v0 = result.get(0)
    v1 = result.get(1)
    if v0:
        print(f"auditor said v0 rest = 1/8 of span: match? {v0[2] == Fraction(1, 8)}")
    if v1:
        print(f"auditor said v1 rest = 5/32 of span: match? {v1[2] == Fraction(5, 32)}")


if __name__ == "__main__":
    main()
