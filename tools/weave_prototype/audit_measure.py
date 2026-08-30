"""Independent audit — dimension: measure (texture statistics).

Recomputes, from out_woven_A.json alone:
  1. per-voice rest %% of total duration
  2. per-voice median cell length in quarter-note beats (cell = maximal gapless run)
  3. at the 1/16 grid, among slots where all 3 voices sound, %% where all 3 attack
  4. per-bar busiest-voice (onset count, ties keep previous) switch rate per bar boundary
  5. per-voice apex midi and its bar (1-based)
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from statistics import median
from typing import Dict, List, Tuple

HERE = Path(__file__).parent
SURFACE = HERE / "out_woven_A.json"
BARS = 18
TOTAL = Fraction(BARS)  # whole-note units, 4/4 => bar = 1
SIXTEENTH = Fraction(1, 16)
VOICES = (0, 1, 2)

raw = json.loads(SURFACE.read_text(encoding="utf-8"))
notes: List[Tuple[Fraction, Fraction, int, int]] = []  # (onset, dur, midi, voice)
for row in raw["notes"]:
    onset = Fraction(row[0])
    dur = Fraction(row[1])
    midi = int(row[3])
    voice = int(row[4])
    assert dur > 0, f"non-positive duration in row {row}"
    assert voice in VOICES, f"bad voice in row {row}"
    notes.append((onset, dur, midi, voice))

by_voice: Dict[int, List[Tuple[Fraction, Fraction, int]]] = {v: [] for v in VOICES}
for onset, dur, midi, voice in notes:
    by_voice[voice].append((onset, dur, midi))
for v in VOICES:
    by_voice[v].sort()
    # sanity: no overlap within a voice
    for a, b in zip(by_voice[v], by_voice[v][1:]):
        assert a[0] + a[1] <= b[0], f"overlap in voice {v} at onset {b[0]}"

# ---- 1. rest % ------------------------------------------------------------
rest_pct: Dict[int, float] = {}
for v in VOICES:
    sounding = sum((d for _, d, _ in by_voice[v]), Fraction(0))
    rest_pct[v] = float((TOTAL - sounding) / TOTAL * 100)

# ---- 2. median cell length (quarter beats) --------------------------------
cell_median: Dict[int, float] = {}
cells_per_voice: Dict[int, List[float]] = {}
for v in VOICES:
    cells: List[float] = []
    run_start = None
    run_end = None
    for onset, dur, _ in by_voice[v]:
        if run_end is not None and onset == run_end:
            run_end = onset + dur
            continue
        if run_start is not None:
            cells.append(float((run_end - run_start) * 4))
        run_start = onset
        run_end = onset + dur
    if run_start is not None:
        cells.append(float((run_end - run_start) * 4))
    cells_per_voice[v] = cells
    cell_median[v] = median(cells)

# ---- 3. 1/16-grid all-sound vs all-attack ---------------------------------
n_slots = int(TOTAL / SIXTEENTH)
sound_grid = {v: [False] * n_slots for v in VOICES}
attack_grid = {v: [False] * n_slots for v in VOICES}
for v in VOICES:
    for onset, dur, _ in by_voice[v]:
        first = int(onset / SIXTEENTH)
        last = int((onset + dur) / SIXTEENTH)  # exclusive slot bound
        # a slot t sounds if onset <= t*1/16 < onset+dur
        start_slot = first if onset == first * SIXTEENTH else first + 1
        for s in range(start_slot, min(last, n_slots)):
            # slot start time s/16 covered iff onset <= s/16 < onset+dur
            t = Fraction(s, 16)
            if onset <= t < onset + dur:
                sound_grid[v][s] = True
        if onset % SIXTEENTH == 0:
            attack_grid[v][int(onset / SIXTEENTH)] = True
        else:
            # off-grid onset: mark the slot it falls in as both sounding-attack?
            # onsets in this surface are all multiples of 1/16 in 4/4; verify.
            raise AssertionError(f"off-grid onset {onset} in voice {v}")

all_sound_slots = [s for s in range(n_slots) if all(sound_grid[v][s] for v in VOICES)]
all_attack = [s for s in all_sound_slots if all(attack_grid[v][s] for v in VOICES)]
all_attack_pct = 100.0 * len(all_attack) / len(all_sound_slots) if all_sound_slots else float("nan")

# ---- 4. busiest-voice switch rate -----------------------------------------
onset_count = [[0] * BARS for _ in VOICES]
for onset, dur, midi, voice in notes:
    bar = int(onset)  # 0-based, since bar = 1 whole note
    assert 0 <= bar < BARS, f"onset {onset} outside {BARS} bars"
    onset_count[voice][bar] += 1

busiest: List[int] = []
prev = None
for b in range(BARS):
    counts = [onset_count[v][b] for v in VOICES]
    best = max(counts)
    winners = [v for v in VOICES if counts[v] == best]
    if prev is not None and prev in winners:
        pick = prev
    else:
        pick = winners[0]
    busiest.append(pick)
    prev = pick
switches = sum(1 for a, b in zip(busiest, busiest[1:]) if a != b)
switch_rate = switches / (BARS - 1)

# ---- 5. apexes ------------------------------------------------------------
apex: Dict[int, Tuple[int, int]] = {}
for v in VOICES:
    best_midi = -1
    best_bar = -1
    for onset, dur, midi in by_voice[v]:
        if midi > best_midi:
            best_midi = midi
            best_bar = int(onset) + 1  # 1-based
    apex[v] = (best_midi, best_bar)

# ---- report ---------------------------------------------------------------
out = {
    "rest_pct": {v: round(rest_pct[v], 2) for v in VOICES},
    "cell_median_qbeats": {v: cell_median[v] for v in VOICES},
    "cell_counts": {v: len(cells_per_voice[v]) for v in VOICES},
    "all_sound_slots": len(all_sound_slots),
    "all_attack_slots": len(all_attack),
    "all_attack_pct": round(all_attack_pct, 2),
    "busiest_per_bar": busiest,
    "switches": switches,
    "switch_rate": round(switch_rate, 4),
    "apex": {v: apex[v] for v in VOICES},
    "total_notes": len(notes),
}
print(json.dumps(out, indent=1))
