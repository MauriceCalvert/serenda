"""Falsifiability fixtures: surfaces the gate MUST reject (and controls it must pass)."""
from __future__ import annotations

from fractions import Fraction as F
from typing import List

from gate import check
from pitch_model import M44, Note, SP

C = {0: (36, 96), 1: (36, 96), 2: (36, 96)}
Q = F(1, 4)


def n(v: int, on: F, dur: F, letter: int, alt: int, octv: int) -> Note:
    return Note(v, on, dur, SP(letter, alt, octv), "fx")


def expect(name: str, notes: List[Note], kinds: List[str]) -> None:
    got = [f.kind for f in check(notes, M44, C)]
    for k in kinds:
        assert k in got, f"{name}: expected {k}, got {got}"
    if not kinds:
        assert not got, f"{name}: expected clean, got {got}"
    print(f"  {name}: OK ({got if got else 'clean'})")


# parallel fifths: C-G -> D-A
expect("parallel P5", [
    n(0, F(0), Q, 4, 0, 4), n(0, Q, Q, 5, 0, 4),      # G4 A4
    n(2, F(0), Q, 0, 0, 4), n(2, Q, Q, 1, 0, 4),      # C4 D4
], ["parallel_perfect"])

# parallel octaves: C-C' -> D-D'
expect("parallel P8", [
    n(0, F(0), Q, 0, 0, 5), n(0, Q, Q, 1, 0, 5),
    n(2, F(0), Q, 0, 0, 4), n(2, Q, Q, 1, 0, 4),
], ["parallel_perfect"])

# contrary octaves: C-C' -> G,-G''
expect("contrary P8", [
    n(0, F(0), Q, 0, 0, 5), n(0, Q, Q, 4, 0, 5),
    n(2, F(0), Q, 0, 0, 4), n(2, Q, Q, 4, 0, 3),
], ["parallel_perfect"])

# antiparallel-free control: C-G -> E-C (5th to 6th) then A-F
expect("clean 5th->6th", [
    n(0, F(0), Q, 4, 0, 4), n(0, Q, Q, 0, 0, 5),
    n(2, F(0), Q, 0, 0, 4), n(2, Q, Q, 2, 0, 4),
], [])

# unprepared strong dissonance: bar start C vs D attacked jointly, leapt away
expect("strong-beat clash", [
    n(0, F(0), Q, 1, 0, 5), n(0, Q, Q, 4, 0, 5),      # D5 leapt to G5
    n(2, F(0), Q, 0, 0, 4), n(2, Q, Q, 2, 0, 4),
], ["unprepared_dissonance"])

# exposed 2nd over sustain: bass holds C whole, treble attacks D on beat 2 and leaps
expect("exposed 2nd over sustain", [
    n(2, F(0), F(1, 1), 0, 0, 4),
    n(0, F(0), Q, 2, 0, 4), n(0, Q, Q, 1, 0, 4), n(0, F(1, 2), F(1, 2), 4, 0, 4),
], ["exposed_2_7_over_sustain"])

# valid passing tone control: E-D-C over sustained C (D on weak 8th)
expect("passing tone clean", [
    n(2, F(0), F(1, 2), 0, 0, 3),
    n(0, F(0), F(1, 8), 2, 0, 4), n(0, F(1, 8), F(1, 8), 1, 0, 4), n(0, Q, Q, 0, 0, 4),
], [])

# suspension control: prepared 7th resolving down by step, clean
expect("suspension clean", [
    n(2, F(0), F(1, 2), 0, 0, 3), n(2, F(1, 2), F(1, 2), 1, 0, 3),   # C3 D3
    n(0, F(0), F(1, 1), 0, 0, 4),                                     # C4 held: 7th over D3
    n(0, F(1, 1), F(1, 2), 6, 0, 3),                                  # resolves B3
    n(2, F(1, 1), F(1, 2), 4, 0, 3),                                  # bass G3 under it
], [])

# masked resolution: another voice attacks B with the resolution
expect("masked resolution", [
    n(2, F(0), F(1, 2), 0, 0, 3), n(2, F(1, 2), F(1, 2), 1, 0, 3),
    n(0, F(0), F(1, 1), 0, 0, 4), n(0, F(1, 1), F(1, 2), 6, 0, 3),
    n(2, F(1, 1), F(1, 2), 6, 0, 2),                                  # bass attacks B2 = masked
], ["masked_resolution"])

# suspension that fails to resolve down: error
expect("suspension no resolution", [
    n(2, F(0), F(1, 2), 0, 0, 3), n(2, F(1, 2), F(1, 2), 1, 0, 3),
    n(0, F(0), F(1, 1), 0, 0, 4), n(0, F(1, 1), F(1, 2), 2, 0, 4),   # leaps up instead
], ["exposed_2_7_over_sustain"])

# bad leap: ascending seventh
expect("leap of a 7th", [
    n(0, F(0), Q, 0, 0, 4), n(0, Q, Q, 6, 0, 4),
    n(2, F(0), F(1, 2), 0, 0, 3),
], ["bad_leap"])

# bad leap: tritone
expect("tritone leap", [
    n(0, F(0), Q, 5, 0, 4), n(0, Q, Q, 6, -1, 3),
    n(2, F(0), F(1, 2), 1, 0, 3),
], ["bad_leap"])

# compass
expect("compass", [n(0, F(0), Q, 0, 0, 8), n(2, F(0), Q, 0, 0, 3)], ["compass"])

# bare fourth with no sixth is NOT a 6/4 (found by the C adversarial audit):
# sustained E5 over attacking B3 on a weak beat, both leaving by leap
expect("bare fourth not 6/4", [
    n(0, F(0), F(1, 2), 2, 0, 5),                                  # E5 held
    n(2, Q, Q, 6, 0, 3), n(2, F(1, 2), Q, 1, 0, 4),                # B3 -> D4 leap
], ["unprepared_dissonance"])

# complete 6/4 control: C-major 6/4 over held G2 at the half-bar stays legal
# (upper voices end the excerpt, so no NCT excuse is available — only clause (c))
expect("complete 6/4 clean", [
    n(2, F(0), F(1, 1), 4, 0, 2),                                  # G2 held
    n(0, F(0), F(1, 2), 6, 0, 4), n(0, F(1, 2), F(1, 2), 0, 0, 5),  # B4 -> C5
    n(1, F(0), F(1, 2), 1, 0, 4), n(1, F(1, 2), F(1, 2), 2, 0, 4),  # D4 -> E4
], [])

# literal repetition: same bar three times
bar = [n(0, F(0), Q, 0, 0, 4), n(0, Q, Q, 2, 0, 4), n(0, F(1, 2), F(1, 2), 4, 0, 4)]
rep3 = [Note(v.voice, v.on + F(b), v.dur, v.sp, "fx") for b in range(3) for v in bar]
expect("literal x3", rep3 + [n(2, F(0), F(3, 1), 0, 0, 3)], ["literal_repeat"])

# contour repetition x4 (transposed copies do NOT trip; identical contour+rhythm does)
seq = []
for b in range(4):
    seq += [n(0, F(b), Q, 4, 0, 4), n(0, F(b) + Q, Q, 2 + (b % 2) * 0, 0, 4),
            n(0, F(b) + F(1, 2), F(1, 2), 4, 0, 4)]
expect("contour x4", seq + [n(2, F(0), F(4, 1), 0, 0, 2)], ["literal_repeat"])

# diatonic sequence control: descending step copies, no literal fault
seqc = []
for b in range(4):
    base = 5 - b
    seqc += [n(0, F(b), F(1, 2), (2 + base) % 7, 0, 4), n(0, F(b) + F(1, 2), F(1, 2), (0 + base) % 7, 0, 4)]
faults = [f.kind for f in check(seqc + [n(2, F(0), F(4, 1), 0, 0, 2)], M44, C)]
assert "literal_repeat" not in faults, faults
print("  sequence copies exempt from literal_repeat: OK")

print("ALL FIXTURES PASS")
