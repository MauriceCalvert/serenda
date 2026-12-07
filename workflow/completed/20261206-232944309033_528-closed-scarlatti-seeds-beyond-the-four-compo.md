## 2026-12-06 (23:29) — #528 closed: scarlatti seeds beyond the four compose (bass loop refusal, band at source, Q1 set ES)

Finding #528 closed (implemented). Record: docs/Tier3_Design/scarlatti_phrase_design.md S12.

Sweep on master eafaad994: 156 essercizio pieces (the four; seeds 1-91 seed-drawn; seeds 1-56 on six minor keys; the
five repros). The repros were already clean; six pieces failed on four causes, all fixed at source:

1. Bass literal_repeat (C/14, Bm/22, Cm/17): `priced_line` takes a prefix refusal (exact DFS under a raised warning
   budget; byte-identical without one); `surface_beat_bass_loops` refuses through the checker's hard `find_loops`, on
   the bass before the span (spans + plan-time cadence stamps, periodic.py) and into the stamp after (`following`).
2. Lead out of band (G/4 MIDI 90): `melody_fill._reached_anchor` opens every bar in its compass.
3. Cadence formula over the instrument (Bm/16 F#6): `planner/cadence_formula.py` (split from
   cadence_planner_octaves, M008) seats an interior formula from the nearest octave that fits, lazily.
4. Two-tune chord_stepping seat out of compass (Gm/51 MIDI 93): `two_tune_fill.seat` with `two_tune_pairs.continues`.

Gate: Q1 set `ES` (46 pieces) committed; it composes 46/46, 0 errors.

After: 156/156 compose, 0 ERRORs; only the six moved (<= 1.9% of notes); 150 byte-identical incl. the four.
Q1 N2,P,A,I,X,SQ,DA,CN,CS,SD,C,V,S,P13,R,L,AA,T,K,G3D,B against master: no .note/.mid differs; the only
differences are checkout paths in the messages of two published pieces that fail identically on both trees
(B_002 pinned stem, B_004 missing entry_spacing.yaml). A first Q1 caught an eager octave seat refusing fugue
Gm/1303; fixed (lazy) and regression-tested.

Tests: tests/scarlatti_seed_robustness_test.py (9, a must-reject fixture per cause); cadence/surface/planner/register
test files 1,275 pass; lawcheck --new-only clean; validate OK.
