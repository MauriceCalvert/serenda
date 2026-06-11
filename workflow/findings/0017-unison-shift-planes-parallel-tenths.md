---
id: 0017
slug: unison-shift-planes-parallel-tenths
severity: medium
disposition: implemented
scope: episode/episode_renderer.py, episode/episode_planner.py
rules: [D004, A002]
blocked_by: []
---

# The unison-knot shift planes episodes into parallel tenths

## Repro

output/v1_3/invention_C_7.note bars 14-16 (operator-flagged
"strange harmony", fourth listening 2026-06-11). Bar 14: leader
A4-E4-C5-G4 over follower F3-C3-A3-E3 -- four strict parallel
tenths; bars 15-16 continue the planing with a ninth on a beat
(B3 over A2) and non-chord F naturals against the "Am v D" slot.
The trace shows three "follower knots at unison ... frame shifted a
third down" lines for this episode.

## Cause

The v1.3 N4 mitigation for #0008 class 4 shifts a unison-locked
follower frame a third down. That cures the octave doubling but
preserves the CONTOUR LOCK: when every grid position is knotted
(dense fragmentation schedules), the follower remains a strict
transposition of the leader -- faux-bourdon planing instead of
counterpoint, and the shifted knots need not be chord tones of the
slot. The lock originates upstream: the episode skeleton's lower
voice for these pairs is (near-)identical in contour to the upper,
so the knots themselves carry no independence (D004: melodic
approach vs harmonic formula conflated at extraction).

## Proposed resolution (for ratification)

Treat the disease at the skeleton: when the extracted lower line's
pitch levels match the upper's within a constant offset for more
than half the knots, re-derive the lower knots from the slot's
chord tones (root/third below the leader per slot) instead of
shifting the copied contour; alternatively thin the follower's knot
mask (knot only the strong beats) so the solver has freedom to move
contrarily between them.

## Resolution

Implemented 2026-06-11 (v1_4_plan M1, OD-3 ruled option a).
`_break_unison_knots` (the frame shift) is deleted;
`_decouple_locked_knots` in src/episode/episode_renderer.py now
detects a contour lock as more than half the follower knots sitting
at ONE constant offset from the resampled leader (offset 0 — the
old unison case — included) and re-derives every locked knot from
its HarmonicGrid slot's chord tones: the nearest root or third on
the follower's own side of the leader (below for the lower voice,
above for the upper after a voice exchange — L004), never closer
than a third, never an octave/unison class against the leader,
consecutive knots never equal, candidates clamped to the voice's pl
range, with tiered relaxation (root/third -> full chord -> any
degree) so a flush register never silently reinstates the doubling.
If one offset still covers more than half the knots afterwards the
knot mask thins to strong beats plus the structural endpoints. The
decoupling runs in all three follower paths (main and both soft
fallbacks) via the shared `_prepare_follower` (M005). Both
interventions are traced.

Verification: seed 7 bars 14-16 — bar 14 lower voice was four
strict parallel tenths (F3-C3-A3-E3 under A4-E4-C5-G4), now
C3-A2-A3-C3 with varied intervals and contrary moments; fixtures in
tests/episode_renderer_test.py include the falsifying case (a
constant-offset frame the old code passed through). 5-seed batch
errors unchanged vs v1_3 (2/1/3/1/1); suite 377 green.