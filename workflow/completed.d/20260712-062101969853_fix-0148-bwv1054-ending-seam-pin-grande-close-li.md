## 2026-07-12 (06:21) — Fix #0148 bwv1054 ending seam: pin grande close + limb-seam truncation

Finding #0148: the bwv1054 da-capo ending seam (register cliff + thin close).

Chosen route (cadence-template, the cleaner design): the ritornello model now
PINS the grand 3-bar cadenza_grande as its final close via a new force_template
param threaded build_cadence_spec -> realise (realise asserts the pinned
template is a legal final-PAC candidate). One decision fixes both mechanical
causes: the 3-bar span lands the da-capo truncation on a clean Epilog cell
seam (after R5s replayed Y), and replay.truncated_at now DROPS whole trailing
cells and asserts no note-tail straddles the seam (the old clip-a-crossing-note
behaviour is gone). _truncation_seam asserts the boundary is a limb seam.

Before (seed 42): motor cut mid-Epilog, the P-cell octave-drop orphaned as a
register cliff, then a thin 2-bar do-ti-do turn landing a bare G4/G2 octave.
After: bar 143 runs full-tilt 16ths to B5/A5/G5, then the grand descent
E4-D4-C4-B3-A3-G3 (6-5-4-3-2-1) over a 4-3-2-5-1 bass, tonic full-bar. No cliff.
Deterministic (byte-identical across runs).

Residual ear-question: the grande floors low (lands G3/G2), so full-tilt
summit height is not reached -- deferred to audition (route 2 / arc-register
lift are the follow-ups).

Tests: tests/ritornello_ending_test.py (9 checks, E004/E007). Targeted run
18 passed (with ritornello_test.py); cadence/planner/genre regression 116 passed.
NOT committed (awaiting operator approval).
