---
id: 394
slug: retrieved-close-seam-lurches-from-an-unhonoured-prep-register
severity: medium
disposition: open
scope: cadence.finals_geometry, cadence.cadence_gesture_render, planner.register_driver_step
rules: [L017]
blocked_by: []
---

## Problem

Surfaced 2026-09-15 by the #0346 Bob -> Chaz checkpoint on invention C/1000. Bob, **isolated** (the two
`.note` files and his rubric only), judged the redrawn close **BROKEN at bar 36 beat 1**. The treble
leaps from A3, at the bottom of its range, to C6 for one semiquaver and drops a seventh. It sounds like a
wrong octave, and the tritone over the bass F#3 is abandoned. Before #0346 the same seed drew a different
final (BWV 821) and closed without a break: a 15-semitone seam, then a trilled C5 over the dominant.

Three pre-existing layers meet with nothing tying them. #0346 only changed which final is drawn:

1. **The two-voice strata reduction splices Bach's voices.** The piece is two-voice, so its retrieved final
   (BWV 990, movement 844: a THREE-voice, 1/16 window) is reduced by `finals_geometry.strata_from_window`
   (`n=2`) to the top and bottom sounding pitch at each attack. The top stratum takes C6 and D5 from Bach's
   running middle voice (C6 D5 G4 C5 E4 ...) and then E5 D5 C5 from the upper voice, which enters a quaver
   later. The splice fabricates the C6-D5 drop and strands the C6/F#3 tritone, whose continuation was in
   the discarded middle stratum. The module docstring already says the strata reduction "jumps between
   voices wherever they cross or one rests"; the three-or-more-voice draw avoids it by reading actuator
   lines. The two-voice draw does not.
2. **The retrieved final is seated by its RESOLUTION only.** `cadence_gesture_render._octave_shift`
   centres the resolving sonority on the gather target that `register_driver_step._stamp_close_handover`
   stamps (`{0: 70, 1: 47}`). The gesture's peak is tested only against the instrument ceiling, and its
   ENTRY note against nothing.
3. **The body's dominant-prep zone is realised an octave under its register window.** The trace plans
   `R2 Register bar 34: v0=(72,69,75)` and realises `R3 Realized bar 34 v0: median 60 delta -12`; bar 35
   is the same. Bars 34-35 are byte-identical before and after #0346. No seam-leap law survives the
   physical `max_leap` excision (`c87fa7b3`), so the A3-C6 seam (27 semitones) passes unexamined.

## Repro

```
compose --genre invention --home-key C --seed 1000 --mechanical --no-pdf --out output\lab
```

`.note`: bar 35 beat 4.5 A3, then bar 36 beat 1 C6 (1/16), D5, E5, D5, C5. `.trace`: the `R2 Register` /
`R3 Realized` lines for bars 34-35. The source window: `data/cadences/bach_finals.json`, `bwv` 990,
`movement_id` 844, `voices` and `verticals`.

## Exposure

Not measured. Layer 1 reaches every two-voice piece (invention, duetto, the two-voice prelude) whose
retrieved final is reduced from a window of three or more voices. Layers 2-3 reach every retrieved close.

## Why its own session

Which layer is wrong needs its own analysis before any fix:
- whether a two-voice close should read Bach's actuator lines (as the N-voice draw does), or refuse a
  window whose strata splice;
- whether the retrieved seat should weigh the gesture's entry as well as its resolution;
- whether the prep-zone episode should honour its register window, against the corpus register of the
  last body bar before Bach's finals.

It moves the close of every retrieved-final piece, so it is ear-gated.
