## 2026-08-16 (14:15) — Prelude no-repeat rule and 0179 seam fix committed

Three commits on s/journey-spine-default (not yet integrated to master):
1. 0179 seam drift (6c44455e): VM holder minted degree in the slot key but emit_span
   stamped the span frame; at a key-area seam they drifted and the engraver crashed.
   _keyed now stamps the holder off slot_at(grid, bar_start). Byte-identical off a seam.
2. body_max_root_run (d9a197de): the device-schedule body takes no identical adjacent
   chord (cap 1; default 2 elsewhere = byte-identical). Fixes the identical adjacent bars
   Bob heard. Overrides Bach prolongation on the prelude path. Split harmonic_grammar (M008).
3. Idiom S4 refused (2793dc9e): global vocabulary; 0306 Route A stands.
VERIFIED: 0179 seed 1001 composes; invention byte-identical; failure sweep at baseline parity.
REMAINING: chord_snap_offsets frame-vs-slot crash -- spun span straddling a key seam;
figure snaps in the frame, cannot reach a chord tone diatonic only in the slot key.
Pre-existing, 2/16 seeds, both caps. Same theme as 0179 -- the next task.
