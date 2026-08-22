## 2026-08-16 (14:28) — chord_snap seam crash fixed -- climax panel bounded at key seam

Root cause: plan_and_sustain_climax re-tiles blocks to widen the far-point climax
panel. widen_climax_panel grew the climax block forward into its follower, refusing
D.modulate/D.solo donors but NOT a follower that starts a new key AREA under an
ordinary device (the spine changes key at block seams under any device). So a Dm
far-point panel absorbed a V-of-G bar (seed 1003 bars 16-18): the block carries one
from_key=Dm while the grid keys bars 17-18 as G, and the figure -- snapping in the
frame -- could not reach G's F#. spun_cell.chord_snap_offsets threw. Same
span-frame-vs-slot-key root as #0179, a different guard.

Fix: widen_climax_panel bounds `take` at the first key-journey seam after the panel,
so a widened block stays single-key. A far point at the end of its key region stays
its 1-bar arrival (graceful, per the existing partial-widen contract). Committed
4d7402f2. Byte-identical where the follower is same-key; a seed that previously
straddled without crashing now narrows (seed 1000: 10->6 errors). Sweep 1000-1015 at
cap 1: 0 failures (was 2). Two falsifiable seam tests.

Branch s/journey-spine-default now: #0179 seam fix (6c44455e), body_max_root_run
(d9a197de), idiom refused (2793dc9e), this (4d7402f2). NOT integrated to master.
NOTE: the no-repeat + chord_snap fixes change some straddling seeds' output (all
correctness -- removed crashes/straddle errors); a fresh ear-batch is worth it before
integration.
