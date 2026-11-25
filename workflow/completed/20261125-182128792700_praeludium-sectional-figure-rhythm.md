## 2026-11-25 (18:21) — Praeludium sectional figure rhythm

Operator on praeludium_003 (C 9/8 seed 4099): "boring, no rhythmic variety". Measured: bars 1-16 of the upper part 18 sixteenths each; bass 3 strikes a bar; longest identical bar rhythm 16 bars.

Cause: one cell, one division, every beat. The per-block cell transforms (far-point diminution, liquidation augment) were both declined, the relief draw came up 0 (a third of pieces do), and in a compound metre the drawn Bach bass is under its hull floor so the bass keeps 850's every-beat strike.

Fix (s/praeludium-rhythm, uncommitted): a sectional figure rhythm. figure_rhythms/sectional.yaml (rules), named by leaping_bass_2v's new optional `figure_rhythm`; planner.figure_rhythm_sections groups the walk's blocks into sections of >= 4 bars and restates the head cell per section in a drawn one-beat rhythm (never the previous section's); planner.cell_beat_rhythm keeps each beat's first and last notes and drops passing tones first. Trace FIGURE line and bar labels name the treatment. Stale "drawn bass not enabled" comments in praeludium.yaml and leaping_bass_2v.yaml corrected.

After, same brief and seed: 0 errors 0 warnings; b1-6 as_drawn, b7-15 long_tail, b16-20 as_drawn, b21-23 snap; upper longest run 16 -> 9 bars, ~40% of notes moved, pitch repeats unchanged. The oboe now breathes on the eighths. Delivered d:\downloads\serenda\praeludium_C_4099_sectional_rhythm.*. Open: the bass in 9/8 (a floor_exceptions ruling is his).
