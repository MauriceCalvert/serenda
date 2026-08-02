## 2026-07-19 (22:44) — Lever 2 follow-up: lighten spun_parallel to the 8th grid (operator: too much parallel rhythm)

Operator ear on the lever-2 audition: "not bad, too much parallel rhythm." The spun_parallel shadow
matched the figure note-for-note (both voices in parallel 16ths = a wall of parallel motion). The
corpus deploys parallel 6ths as a HIGHLIGHT, not a dense default.

Fix: the parallel companion now strikes only on the 8th-note grid (figuration_spun_parallel:
spin_bar_parallel skips figure notes whose onset is off the 1/8 grid), so the shadow is ~half the
figure's density -- the off-8th 16ths run un-shadowed. Each shadow note stays co-incident with its
figure note (no sustain), so the lines still never cross. Parallel-6th, parallel-perfect-free by
construction unchanged.

Confirmed: seed 1007/C --bars 30 -> 30 bars, 467 notes (was 519), 0 error/0 warning, 0 parallels;
the parallel spans' second voice drops from 34/34 to ~34/20 (v0 figure runs 16ths, v1 shadow on the
8ths). tests/spun_parallel_texture_test.py updated + green (4). Re-rendered + re-delivered to
d:\downloads\prelude_fortspinnung_C_1007\.

NOT committed/merged. Continuing to lever 3 (harmonic enrichment).
