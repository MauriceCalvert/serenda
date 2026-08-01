## 2026-08-01 (22:39) — 0236 -- five structural discriminators measured, all dead; the framing is probably wrong

With both halves of the study finally in hand -- the generated rejects were in
tests/fixtures/repetition/reject all along, contrary to what I said earlier --
every structural discriminator that suggests itself was measured against the 8
real-Bach flags and the 4 generated rejects.

All five fail, and the pattern is the useful part. Period in bars: both are
sub-bar (generated 0.88). Distinct-pitch count: widening spares BWV 783 and still
flags BWV 999. Is the other voice looping: REFUTED, the relaxation takes all four
rejects to zero. Does the harmony travel: the generated collapses travel too,
3-of-4 distinct pitch-class sets per bar. Period in events separates on this
sample (3/4/8/9 against 14) but that is a threshold fitted to four pieces.

On every structural measure tried, a collapsing generated tail and a real Bach
held figure are THE SAME SHAPE. What the ear hears is not in the loop.

Which suggests the finding is aimed at the wrong thing. This gate is a
pre-audition gate on GENERATED output and it does that job -- all four rejects
flag, all four pass fixtures are clean. It meets real Bach only when
corpus_check_cli runs the checker over the corpus, an analysis use it was never
tuned for. BWV 999 really does hold one figure for five bars; calling that an
error in an analysis report is a reporting decision, not a detection one.

So the next move is about severity and audience rather than a sixth
discriminator, and it is the operator's, because it decides what an analysis
report means.
