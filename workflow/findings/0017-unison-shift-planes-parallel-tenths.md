---
id: 0017
slug: unison-shift-planes-parallel-tenths
severity: medium
disposition: open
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