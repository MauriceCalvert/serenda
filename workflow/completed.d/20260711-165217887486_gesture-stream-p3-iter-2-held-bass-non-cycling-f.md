## 2026-07-11 (16:52) — Gesture-stream P3 iter 2: held bass + non-cycling folds + peak-need (finding #118)

Operator's specific ear-notes on P3 v2: "bars 10,13,22 ugly repeated bass note; bar 11 ugly repeated 2
notes; bar 23 repetitive" -- all REPETITION. On s/gesture-stream-d3. Three targeted fixes:

1. HELD BASS: the busy bass was rendering 16 identical root 16ths (machine-gun). The support voice is now
   ONE held root per bar (moves at the harmonic rhythm, oblique under the figure) -- bass repeated-note
   bars 3 -> 0. Its rhythm/tonal stream feeds P4 (CONVERSATION), not the P3 surface.
2. NON-CYCLING FOLD CONTOURS: each tonal verb is now a diatonic ZIGZAG (step, lo, hi) folded to exactly
   the bar's note count, so a 16-note bar traces a whole up-and-return shape instead of repeating an
   8-pattern twice (bar 23 "repetitive"; bar 11 "repeated 2 notes"). repeat is a small broken third<->
   fifth zigzag, not identical notes.
3. ALWAYS-DIRECTIONAL NEED: tonal need keyed on the arch PEAK position (+1 up to the peak, -1 after), not
   the rounded per-bar slope -- kills the flat-apex need=0 plateau that summoned the count-dominant
   `repeat` verb. The melody is always going somewhere.

RESULT (compose --genre gesture_stream --home-key C --seed 42): 32 bars, 273 notes, 0 errors. melody
stutters 0, bass repeated-note bars 0, 2-pitch bars 0. Clear register ARCH: first half climbs to ~88
(bar 15), second half descends to 54 (bar 26); varied fold-figures (scales/arpeggios up-and-return) over
a clean held bass. lawcheck clean; 27 gesture tests; prelude/minuet no regression. Re-rendered
D:\Downloads\gesture_stream\ (harpsichord).

STILL OPEN: the held whole-note bass is functional but static (active bass = P4); the 6-note bars are
similar arpeggio/scale shapes (varied within-bar, but a family); the long descent of the 2nd half.
Ear-gated -- awaiting verdict.
