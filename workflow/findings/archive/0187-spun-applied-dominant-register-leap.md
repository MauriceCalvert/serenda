---
id: 0187
slug: spun-applied-dominant-register-leap
severity: medium
disposition: superseded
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

## Re-measured 2026-07-31 -- confirmed verbatim, and the ORDER is now settled

`tests/spun_applied_dominant_test.py` still fails exactly as filed (`1 failed, 7 passed`;
`seed 1007/C: figure leaps 27 st (> 2 octaves)`). One thing this finding does not say: the
leap is also an **error-severity piece fault**, `physical_leap @21 'leap 54->81 = 27
semitones exceeds the instrument's physical ceiling 24 on voice 0'`.

The 2026-07-22 root-cause analysis reproduces numerically on today's tree. Instrumenting
`_thread_bar_octave` over the 1007/C compose prints, at the bar-22 span opening:

```
SEAM prev=None first=81 barspan=[60,81] (21st) compass=[53,89] k_range=[0,0] applied k=0
```

-- this finding's numbers verbatim, and `k_range=[0,0]` proves no whole-octave shift is
legal (down puts 60 below 53, up puts 81 above 89). The post-hoc clamp is bounded to zero,
as claimed.

**Two refinements that settle the build order.**

1. `prev=None`. Bar 22 is a span's first bar, and `prev_fig_last` is reset per span
   (`figuration_spun_gesture.py:234`), so the thread was never even offered a reference
   here. **[[0175]]'s cross-span carry is a PREREQUISITE, not an alternative** -- the
   finding lists them as options 1 and 2 as though either would do.
2. The compass lock is **not** universal. Other seams in the same piece print
   `k_range=[-1,0]` and `[0,1]`, so the carry WOULD close those. The 27-st seam is the
   residue that only a draw-time gate reaches.

So the two are complementary and strictly ordered: **the carry first (it closes the seams
that have headroom), then this gate (it reaches the ones that do not).** Option 1 remains
correct and is now specifiable exactly: a `_SEAM_OCTAVE_HEADROOM = 12` predicate
(`(lo - inst_low) >= 12 or (inst_high - hi) >= 12` -- precisely the condition for
`k_min <= -1 or k_max >= 1`) added to `cell_seats_spans`
(`figuration_spun_gesture.py:294`), which today tests only born-in-compass and never
headroom.

Ear-gated: it changes which head is drawn. Step 3 of the single coupled change described in
[[0175]].

## MEASURED 2026-08-01 -- the draw-time gate is INFEASIBLE: it turns a fault into a crash

Option 1 was specified exactly and then enumerated before being written: every kopfmotiv
candidate for all 60 sweep points, forcing the seat gate to reject, catching the generator's
assert, and scoring each candidate against the exact render prediction.

* With the specified predicate on **every spun bar, 14 of 60 seed/key combinations have NO
  passing candidate** among the 20 offered. `generate_subject_cell` asserts "no seatable spun
  cell" and the genre stops composing -- an error-severity fault becomes a hard stop.
* Restricted to span-OPENING bars only, **4 of 60 still have none** (`1007/D`, `3331/D`,
  `555/G`, `2024/G`).
* Where it does pass, the accepted candidate is typically ranked **5th to 14th**, so it
  discards the top-ranked kopfmotiv on nearly every piece: the SUBJECT of essentially every
  `prelude_fortspinnung` changes.

Not built. The prerequisite ordering recorded here on 2026-07-31 is also void, because
[[0175]]'s carry is itself a no-op at this seam (`k_range = [0,0]`, confirmed again) -- so
"the carry first, then the gate" describes two steps neither of which reaches this fault.

The real constraint is the one the generator's own assert names: a 36-st figure compass against
drawn cells spanning 17-22 st of it. Widening the compass, or scoring cells on their reach, is
the live direction -- and it is a scoring change, so it is the operator's.

**Disposition stays open; option 1 is refuted, not merely deferred.**

## SUPERSEDED 2026-08-01 by [#0229](0229-drawn-cell-reach-leaves-no-octave-headroom-in-the-figure-compass.md)

This finding's option 1 -- a draw-time headroom gate -- is REFUTED by the enumeration recorded
above: it leaves 14 of 60 seed/key combinations with no seatable cell, so the genre stops
composing. A gate cannot select for a property the candidate pool does not contain, which is the
L021 shape: fix the infeasibility at the draw, do not screen for it downstream.

Options 2 and 3 fall with it -- 2 is [[0175]]'s carry, itself refuted, and 3 accepts the fault.

The 27-st leap on `1007/C` is real and unfixed, and
`tests/spun_applied_dominant_test.py::check_figure_has_no_gross_register_leap` still fails on
it. That test stays red on purpose: it is the live gate on #0229, which owns the cause (a
17-22 st cell drawn into a 36-st compass) and the fix direction (widen the compass, or score
cells on reach -- a change to the candidate POOL rather than a filter over one that cannot
satisfy it).
