## 2026-08-26 (14:19) — 0331 span-seam register reset -- state-bar joint cost

Fixed #0331's `physical_leap` span seam at root. `figure_register_trajectory._seated_root`'s
STATE branch no longer filters to a hard +-7 home-leash then breaks ties by prev; it takes the
seat minimising `|m - home| + |m - prev|` (jointly nearest register home and the previous line).
No pool narrowing, no compass floor, no clamp -- exactly what the finding's "Not a fix target"
demanded.

Corpus (data/mined/preludes/decorated, 96 movts): running-voice bar-seam register move is median
2, p95 11, p99 19 st; a two-octave snap was in the 0.2% tail AND over the 24-st physical ceiling.

Result, prelude seeds 1-24 (4/4): Bb/15 b12 F6->E4 (25 st, unplayable) -> F6->E5 (+13), descent
finishing over b12->b13 (+15), both legal; seed 15 now 0 error / 0 warning. Errors 3->2 (the two
survivors are the handoff's out-of-scope mechanical siblings Bb/22 voice_crossing, C/17
parallel_perfect). Warning table unchanged (6 bar_shape_repeat + 4 exposed_second). No follow-on
fault. Inventions 1000-1002: identical 6 pre-existing errors before/after -- no cross-genre
regression.

Bob (isolated, seed 15): "fit to hear"; did NOT flag the b11-12 seam. The tears he named (b6->7,
b9->10) are CARRIER-SWAP seams, a separate class -> filed as finding #0333 (operator ruling).

An earlier attempt (prev-first over a widened pool) locked a rosalia into a literal_repeat (seed
23) and was reverted; the joint cost does not lock because home is co-equal. Test:
tests/figure_register_seam_test.py (must-reject: the stranded home seat = the leap).

#0331 flipped implemented. Next (operator-directed): #0333 carrier-swap seam.
