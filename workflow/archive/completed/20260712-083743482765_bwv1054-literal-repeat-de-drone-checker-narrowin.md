## 2026-07-12 (08:37) — bwv1054 literal-repeat de-drone + checker narrowing (#0158)

The PAD plateau motor droned one octave dyad for whole plateaus (literal_repeat
x16/x24). Rewrote it to ARPEGGIATE the triad across the plateau (verbs_solo
spin_bar), killing every multi-bar drone while keeping the oblique-against-bass
octave-oscillation (no parallel 12ths). Per operator ruling, narrowed the hard
literal_repeat checker (checker/repetition) to spare a genuine short (<=2-bar)
2-pitch bariolage/drum idiom while still catching >2-distinct figures at any span
and 2-pitch drones >=3 bars. bwv1054 G/42: 36 -> 0 errors. Falsifiable tests in
tests/ritornello_pad_test.py + tests/repetition_test.py. Ear-approved "best piece
so far".
