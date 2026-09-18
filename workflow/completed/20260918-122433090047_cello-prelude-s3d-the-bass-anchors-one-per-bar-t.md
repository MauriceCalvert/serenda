## 2026-09-18 (12:24) — Cello prelude S3d: the bass anchors, one per bar, the move tied to the member it reaches

Build stage S3d of docs/Tier3_Design/cello_prelude.md (design, both gate runs, compose in S8.13; S8.3 revised).

Facts [MEAS on notes, HAND on roots; census statistic 8, new]: one anchor per bar -- the pedal in a pedal run, else the lowest struck triad member (no weight floor) or decided seventh. At a fixed register the open octave is chance (S2.12), so the role law is register per role: anchors live in the family band C2-A3 in every key. Every open-class pedal BLOCK sits on its open string (5/5 major models, 7/8 family); the final is the tonic on its lowest octave (3/3); a free anchor never repeats its neighbour (0/60). A falling step lands on an inversion, never a root: family lines into free anchors reach a root by a falling step 1 time in 37, a third 5 in 15. Step RUNS (>=3 steps one way, 1009 76-81, 1008 17-20 and 54-59) are devices.

Design: anchors are one conditioned chain over segments (pedal run / close / bar), exact backward-forward sampling like the walk. Fixed: open-class blocks on their string, the close on the tonic's lowest seat, root chains on roots. Drawn in the band: other pedals' octaves, free bars' member+octave. Weights: into a free anchor = model's member count x family P(class | member) x family P(size | class); into a fixed anchor = family entry-class share x size share; no repeat; no size past 14. Carried as BassAnchor on FormalPlan.bass, traced L1 Bass; realiser untouched until S4.

FIRST GATE RUN FAILED (1009 falling steps 0.110 vs [0.173, 0.461]) -- two defects of mine: independent member/move weights (the tie above), and device lines (4/2 sevenths, the run into the closing pedal) counted as free habits, S3a's own lesson unapplied. Recorded, redesigned, re-predicted. Second run: gate met on both models (members, lines into free, entries into fixed, all in Bach's Wilson bands at his own bars; 200/200 distinct), with quantitative misses recorded (1007 thirds 0.31 vs predicted 0.45; falling steps near band floors) -- no weight moved to chase the gate.

Confirming compose (output/s3d_confirm) exactly as predicted: both L1 Bass lines token for token; every .note/.mid/.ly/.mxl byte-identical to S3b; checker 0E/5W (1000), 2E skeleton/10W (1001). Bob/Chaz not run: the surface is S3b's skeleton byte for byte, no audition candidate before S4.

Also fixed at the clean state: the grammar loaders hard-coded the genre's grammar dir (M010) -- the slice now comes from the genre's plan_models (solo_line_slice.py) for models and grammar alike; duplicated _plan/_wilson test helpers -> tests/solo_line_fixtures.py; stale STAGE comment in data/genres/cello_prelude.yaml.

Tests: tests/solo_line_bass_test.py (30), tests/analysis/cello_prelude_bass_rules_test.py (8: Bach's anchors keep every rule); 195 targeted green; lawcheck clean; M008 measured (max 78/80).

Owed: the seventh (grid carries triads -> S4 plans it where the line sounds it; then the 4/2 bass), then the run into the closing pedal (needs V7 and vii-dim7/V in the vocabulary). Next: S4 the line.
