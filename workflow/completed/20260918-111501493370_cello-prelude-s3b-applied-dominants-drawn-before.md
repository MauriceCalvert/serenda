## 2026-09-18 (11:15) — Cello prelude S3b: applied dominants drawn before a falling fifth

Build stage S3b of docs/Tier3_Design/cello_prelude.md (design, prediction, outcome in S8.12).

Fact [HAND, census statistic 7, new]: the three preludes carry 19 applied dominants (a dom7 on a root other than V, or a major triad on a degree whose own triad is minor); 15 resolve by a perfect falling fifth into the chord they tonicize, 4 otherwise (cadential 6-4, deceptive steps -- not modelled). Before a perfect falling fifth, pooled by degree: major I 2/5, ii 4/12, iii 1/5, vi 1/5, vii 0/2; minor i 2/7, ii 2/4, VII 2/2. V left out: the planner makes the key's own dominant a dominant wherever it resolves.

Design: after the walk, each bar whose root falls a perfect fifth into a major or minor triad becomes the applied dominant of that chord with the mined share (solo_line_quality.py; the draw continues the walk's seeded stream). The grid builds it as the planner's existing secondary-dominant slot, through a new opt-in on plan_harmonic_grid (`secondaries`, stamped by harmonic_planner_dominant.apply_planned_secondaries, which refuses a planned dominant on the wrong root); every other genre byte-identical. A minor key's V is major wherever it resolves, so a chord applied to it is named V/V. The seventh is left to the line (S4): on I (V7/IV) it is the whole difference.

Gate: over 200 draws per model every degree's applied share sits in Bach's Wilson band (ii 0.31-0.34, I 0.38-0.41, iii 0.16-0.25, vi 0.24, vii 0); every applied chord is the dominant of the next. Confirming compose (output/s3b_confirm) exactly as predicted: seed 1000 V/V at 29, 0 errors, still 9 pitch classes (its F# already sounded); seed 1001 V/V, V/ii, V/V, V/IV at 19/38/44/48, 11 pitch classes (monotone warning gone), the skeleton's two literal_repeats at 6-8 and 81-88 unchanged. Unpredicted but understood: the raised thirds regroup one skeleton bar_shape_repeat run (non-gating).

Tests: tests/solo_line_quality_test.py (11: dominant-of-next, the gate, vii never applied, the grid raises the third, two planner/table refusal families). 148 targeted tests green incl. harmonic_planner_test; lawcheck clean; M008 measured (planner 76/80, dominant 77/80).

Next: S3c the beat-3 in-bar changes (1007's model), S3d the bass anchors by the role law, then S4 the line.
