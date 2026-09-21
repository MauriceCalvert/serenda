## 2026-09-21 (22:20) — The elided pivot is authored not mined: #0439 class 2 refuted, the finding closes

#0439's last live class -- the ELIDED PIVOT -- is REFUTED by the corpus and the finding is CLOSED
(`implemented`, archived, branch `s/f0439-pivot` @`2218528c`). No generator change: the diff is two
new tools, one doc correction and the archive move, so not a note of music differs from master.

The class stayed open on a condition it set itself: the 40-55% statistic "has no target to be
judged against ... That measurement is the work, it needs the corpus." Made, with ONE instrument
on both sides (`tools/probe_pivot_slot.py`), the chord identical by construction -- the dominant
triad of the incoming key over the second half-bar of the last outgoing bar.

  ours, every elided pivot slot         7 half-bars    13/66   = 0.20 outside, 5/25 = 0.20 on beats
  ours, every planned slot            443 half-bars  1069/3604 = 0.30
  Bach, every interior key seam        57 half-bars   472/736  = 0.64 outside, 152/243 = 0.63
  Bach, same-area control, SAME chord 118 half-bars  1012/1457 = 0.69
  Bach, FLOOR vs his OWN chord        173 half-bars   836/2287 = 0.37

A pivot slot is the BEST-stated slot in our output and better than the FLOOR -- the share any
single chord leaves outside a half-bar of Bach's texture. His seam half-bar is indistinguishable
from any other bar of the same area measured against the same chord.

The deeper negative result, worth more than the refutation: BACH DOES NOT VOICE A KEY SEAM AS THE
INCOMING DOMINANT. `tHarmony`'s own reading makes the last chord of the approach I of the incoming
key in 16/57 seams and V in only 8/57; the incoming leading tone sounds in 18/57. Settled seams
(both areas >= 2 bars) 0.69 / V=3/29; one bar EARLIER, the one confound that could have hidden the
device if a detector declares a key late, is WORSE at 0.71 / V=6/39. So the elided pivot is
AUTHORED, not mined -- now recorded as such in `interior_cadence_confirmation.md`, beside the
elision mechanism that already said so. The design is not retracted; its ear gate was closed by
operator ruling 2026-09-15.

THE CHECKER'S SILENCE IS CORRECT and the rule that would have objected must not be built. It
reproduces exactly -- nothing at 7 of 7 pivots, including the worst (Am/1000 bar 12, 5/8 outside)
-- because `check_chord_stated` is a PRESENCE test on the root and the root sounds at all seven. A
SHARE rule calibrated to catch the reported 40-55% rejects 53 of Bach's 57 seam half-bars at a 0.40
cut and 44 of 57 at 0.55; a positional variant fares no better, his seams being 0.63 outside ON THE
BEATS. No threshold puts us on one side and Bach on the other. That is the 2026-08-24 ruling which
retired the third-requirement -- "if Bach does it, so can we" -- with the number attached.

Also re-read: two of the original three 40-55% rows were never pivot slots. The pivot slot is the
SECOND half-bar (the finding's own chord column shows it: D-F#-A is the dominant of G, D-F-A is
not); the beats 1-2 rows are the ordinary slot before it. On current master the band is empty --
C/1336 bar 10 now reads 2/10, F/1168 bar 12 0/11 and bar 17 1/10.

Population and method: the `inventions` slice restricted to the nine movements whose metre HAS a
half-bar; BWV 774/775/777 (3/8), 779/780 (3/4) and 781 (9/8) excluded BY NAME, a triple bar's
midpoint falling inside a beat. Six inventions composed and read, not swept. No dance composed.
`tools/probe_pivot_slot_test.py` pins the pure core, including the key-area COLLAPSE that would
otherwise invent a seam per corpus segment and inflate every denominator.

Gates: pytest 5 passed, lawcheck exit 0 with explicit paths, validate.py 489 findings valid.
