"""Independent trio-texture audit of out_woven_C.json.

Recomputes, from the raw note rows only:
  (1) subject-statement bearing (provenance ':S@', bar prefix 'bN/') per bar/voice
  (2) rest fraction per voice over the 16-bar span
  (3) median maximal-gapless-run ("cell") length per voice, in quarter beats
  (4) register order v0 >= v1 >= v2 at every 1/16 slot where sounding
  (5) apex midi + bar per upper voice
"""
from __future__ import annotations

import json
import re
from fractions import Fraction
from statistics import median

PATH = (
    "C:/Users/Momo/AppData/Local/Temp/claude/"
    "D--projects-Barok-barok-source-serenda/"
    "797074b0-6ede-4077-b7bc-3c7bdca9e646/scratchpad/weave/out_woven_C.json"
)

BAR = Fraction(3, 4)          # whole-note units per 6/8 bar
N_BARS = 16
SPAN = BAR * N_BARS           # 12 whole-note units
SIXT = Fraction(1, 16)
VOICES = (0, 1, 2)


def main() -> None:
    with open(PATH, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    rows = data["notes"]

    notes = []  # (onset, dur, midi, voice, prov)
    for onset_s, dur_s, _name, midi, voice, prov in rows:
        onset = Fraction(onset_s)
        dur = Fraction(dur_s)
        assert dur > 0, f"non-positive duration {dur_s}"
        assert voice in VOICES, f"unknown voice {voice}"
        notes.append((onset, dur, int(midi), int(voice), str(prov)))
    notes.sort(key=lambda n: (n[3], n[0]))

    by_voice: dict[int, list[tuple[Fraction, Fraction, int, str]]] = {v: [] for v in VOICES}
    for onset, dur, midi, voice, prov in notes:
        by_voice[voice].append((onset, dur, midi, prov))

    max_off = max(o + d for o, d, _m, _v, _p in notes)
    print(f"notes={len(notes)} max_offset={max_off} (expected span {SPAN})")

    # ---------- (1) subject bearing ----------
    subj_bar_voices: dict[int, set[int]] = {}
    cell_subject_rows = 0
    bad_prov = []
    for onset, dur, midi, voice, prov in notes:
        if ":S@" not in prov:
            if "S[" in prov:
                cell_subject_rows += 1
            continue
        m = re.match(r"^b(\d+)/v(\d+):S@", prov)
        if m is None:
            bad_prov.append(prov)
            continue
        bar = int(m.group(1))
        pv = int(m.group(2))
        if pv != voice:
            bad_prov.append(f"{prov} (row voice {voice})")
        subj_bar_voices.setdefault(bar, set()).add(voice)

    subj_bars = sorted(subj_bar_voices)
    seq = [(b, sorted(subj_bar_voices[b])) for b in subj_bars]
    v2_bears = [b for b, vs in seq if 2 in vs]
    multi = [(b, vs) for b, vs in seq if len(vs) != 1]
    alternates = True
    for (b1, vs1), (b2, vs2) in zip(seq, seq[1:]):
        if len(vs1) == 1 and len(vs2) == 1 and b2 == b1 + 1 and vs1 == vs2:
            alternates = False
    print("\n(1) subject statements (':S@'):")
    print(f"  bars -> voices: {seq}")
    print(f"  bars covered: {subj_bars[0] if subj_bars else None}..{subj_bars[-1] if subj_bars else None}"
          f" contiguous={subj_bars == list(range(subj_bars[0], subj_bars[-1] + 1)) if subj_bars else False}")
    print(f"  voice2 bears subject in bars: {v2_bears}")
    print(f"  bars with !=1 bearing voice: {multi}")
    print(f"  strict per-bar alternation (adjacent bars differ): {alternates}")
    print(f"  unparsed/mismatched provenances: {bad_prov}")
    print(f"  (cell rows 'S[' present, excluded: {cell_subject_rows})")

    # ---------- (2) rest fractions ----------
    print("\n(2) rest fraction per voice (span = 16 bars = 12 whole units):")
    rest_frac: dict[int, Fraction] = {}
    for v in VOICES:
        ivs = sorted((o, o + d) for o, d, _m, _p in by_voice[v])
        merged: list[list[Fraction]] = []
        for lo, hi in ivs:
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        sounding = sum((hi - lo for lo, hi in merged), Fraction(0))
        rest_frac[v] = 1 - Fraction(sounding, SPAN)
        print(f"  v{v}: sounding={sounding} rest={rest_frac[v]} = {float(rest_frac[v]) * 100:.2f}%")

    # ---------- (3) cell lengths (maximal gapless runs), quarter beats ----------
    print("\n(3) cells (maximal gapless note runs), lengths in quarter beats:")
    cell_stats: dict[int, tuple[float, int, list[float]]] = {}
    for v in VOICES:
        ns = sorted(by_voice[v])
        cells: list[Fraction] = []
        run_start, run_end = None, None
        overlaps = 0
        for o, d, _m, _p in ns:
            if run_start is None:
                run_start, run_end = o, o + d
                continue
            if o == run_end:
                run_end = o + d
            elif o < run_end:
                overlaps += 1
                run_end = max(run_end, o + d)
            else:
                cells.append(run_end - run_start)
                run_start, run_end = o, o + d
        if run_start is not None:
            cells.append(run_end - run_start)
        qb = [float(c * 4) for c in cells]
        med = median(qb) if qb else 0.0
        cell_stats[v] = (med, len(qb), qb)
        print(f"  v{v}: n_cells={len(qb)} median={med} overlapping_notes={overlaps}")
        print(f"       lengths={qb}")

    # ---------- (4) register order at every 1/16 slot ----------
    print("\n(4) register order at 1/16 slots:")
    n_slots = int(SPAN / SIXT)
    crossings = []
    for i in range(n_slots):
        t = i * SIXT
        sounding: dict[int, int] = {}
        for v in VOICES:
            for o, d, m, _p in by_voice[v]:
                if o <= t < o + d:
                    sounding[v] = m
                    break
        for hi_v, lo_v in ((0, 1), (0, 2), (1, 2)):
            if hi_v in sounding and lo_v in sounding and sounding[hi_v] < sounding[lo_v]:
                bar = int(t / BAR) + 1
                crossings.append((str(t), bar, hi_v, lo_v, sounding[hi_v], sounding[lo_v]))
    print(f"  slots checked={n_slots} crossings={len(crossings)}")
    for c in crossings[:20]:
        print(f"    t={c[0]} bar {c[1]}: v{c[2]}(midi {c[4]}) < v{c[3]}(midi {c[5]})")

    # ---------- (5) apexes ----------
    print("\n(5) apexes:")
    for v in (0, 1, 2):
        peak = max(m for _o, _d, m, _p in by_voice[v])
        bars = sorted({int(o / BAR) + 1 for o, _d, m, _p in by_voice[v] if m == peak})
        print(f"  v{v}: apex midi={peak} in bar(s) {bars}")


if __name__ == "__main__":
    main()
