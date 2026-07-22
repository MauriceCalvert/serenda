---
id: 0187
slug: spun-applied-dominant-register-leap
severity: medium
disposition: open
scope: src/figuration
rules: [D013]
blocked_by: []
---

# prelude_fortspinnung seed 1007 leaps 27 semitones in the spun upper voice

`tests/spun_applied_dominant_test.py::check_figure_has_no_gross_register_leap` composes
`prelude_fortspinnung` across a seed/key sweep and asserts no adjacent voice-0 leap
exceeds two octaves (24 st). Seed 1007 / key C produces a **27-semitone** leap:

```
AssertionError: seed 1007/C: figure leaps 27 st (> 2 octaves)
```

## Status

Pre-existing, newly **exposed** (not caused) by
[[0186-gestureseed-missing-minor-affinity-field]]: before that fix the genre crashed in
`melody_head` before this test could run, so the gate was red-via-crash on `master`
(74c4d55). With the genre now composing, the underlying spun-figure register issue is
visible. Relates to the incomplete "spun applied dominants" work (needs the spun-texture
grid pass) and the standing register-overflow theme (cf. #0160 voice-0 overflow).

## Repro

```
python tools/compose.py --genre prelude_fortspinnung --home-key C --seed 1007 --out <dir>
```
then measure the max adjacent leap of voice 0.

## Root cause (2026-07-22 analysis — a POST-HOC octave clamp cannot fix it)

Instrumented the exact seam: voice 0 (the figure) leaps p54 (end of the bar-19–21
spun_suspension span) → p81 (start of the bar-22 spun_parallel span). A whole-octave shift
of the bar-22 figure (the sanctioned shape-preserving repair) **cannot move it**:

```
prev=54 first=81  bar span=[60,81] (21 st wide)  fig compass=[53,89]
  shift -12 -> bottom 48 < 53 (underflow);  shift +12 -> top 93 > 89 (overflow)
```

The drawn cell's bar span (21 st) leaves exactly **one** born-in octave in the figure
instrument's 3-octave compass, and that octave sits 27 st above the previous span's low
close. The only *connecting* seat (first ∈ [74,78]) is a **3-semitone**, non-octave shift,
which breaks the cell's chord-tone alignment (harmony) — illegal. So the seam is
**unfixable at render time by octave transposition**; it is a **draw-time feasibility**
problem (L021).

It is also a genuine **regression of [[0186-gestureseed-missing-minor-affinity-field]]**:
before that fix, 1007/C drew a *narrower* head and passed at 24 st; the now-active
`minor_affinity` mode-bias selects a wide-reach head whose cell has no seam-connecting
octave. This is the same class as the deferred #0175 (cross-span figure register): its
clean fix (seed each span from the previous span's close) was built and **reverted** —
it introduced `exposed_second` faults and needs the seam-veto of #0177.

A verified-and-reverted attempt (this branch, discarded): thread the previous span's last
figure pitch across the seam and octave-clamp the first bar (with the support re-seating).
It is correct in principle and byte-neutral off the device_schedule path, but the compass
lock above defeats it on this exact seam (shift bounded to 0). Kept out.

## Fix direction (options for the operator — all ear-gated, none built)

1. **Draw-time gate (root, recommended).** Extend the head/cell seat gate (#0163
   `cell_seats_spans`, which `minor_affinity` now feeds) to also reject a cell that cannot
   seat within two octaves of its neighbouring spans, so `choose_head` picks a
   seam-connecting head. Changes which head is drawn → the operator's ear judges.
2. **Cross-span seat continuity (the deferred #0175 rework).** Seat each span's figure
   opening from the previous span's closing register (not post-hoc), which needs the #0177
   seam-veto to avoid the `exposed_second` faults that reverted it before.
3. **Accept** as the residual of deferred #0175 and mark the test an expected-limitation
   gate for the incomplete spun-applied-dominant feature.
