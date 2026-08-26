## 2026-08-26 (15:18) — Prelude mechanical siblings -- C/17 parallel, Bb/22 crossing

The two mechanical siblings from the thorny-issues handoff (NOT design work).
Prelude seeds 1-24 now compose 0 errors (was 2).

C/17 b18 parallel_perfect (A5/A2 -> G5/G2): the spun_suspension resolution moves
the support down a step (unlike the lean, which re-strikes a held pitch); if the
figure descends with it into a perfect, it planes a parallel the plain-support
path would have vetoed. Now filtered through the ONE D013 detector (L017):
_resolution_planes_a_parallel reads the figure across the resolution onset (the
note ending there -> the note at it) against the support's lean->resolution; a
suspension that can only resolve into a parallel declines to the parallel-checked
plain support.

Bb/22 b22 voice_crossing (shadow F4 over soprano D4): spin_bar_parallel's per-bar
seam shift is an octave count applied to every note; where a later note DROPS, it
flips the 6th-below into a 3rd-ABOVE the figure. Added a per-note side-guard
(_seat_shadow) that re-octaves the shadow back below its concurrent figure note
while an in-compass octave is there -- interval class preserved, seam shift
untouched where it already sits right.

No regression: inventions 1000-1004 identical error surface; warnings unchanged
(the monotone_pitch_field on Eb_23 is the S10.6 gate, not new). Tests:
tests/prelude_siblings_test.py (must-reject: A2->G2 under A5->G5; a shadow that
would cross a dropping figure).
