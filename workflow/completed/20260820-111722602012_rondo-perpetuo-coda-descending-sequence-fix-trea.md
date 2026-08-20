## 2026-08-20 (11:17) — rondo_perpetuo: coda descending SEQUENCE (fix treading-water)

Fixed Bob's residual coda reservation (operator: "vary the coda pairs so they don't tread water")
on the rondo_perpetuo (worktree s/violin-capriccio, seed 1000, D, @130). One change, in
`rondo_perpetuo_support._bar_material` coda branch.

Root cause (measured, not guessed): the coda alternated head/tail cells, both turned into pure
descending runs by step_run(-1). A descending run is seated lowest-note-on-root, so its TOP note =
degree + reach. head reach 5, tail reach 6; over the descending degree sequence (3,2,1,7) the
mismatched reaches made (degree+reach) coincide per pair -- bar21(3+5) & bar22(2+6) both top D,
bar23(1+5) & bar24(7+6) both top B -- so each pair OPENED with the identical hexachord (verified in
the .note: 21==22 = D6-C#6-B5-A5-G5-F#5, 23==24 = B4-A4-G4-F#4-E4-D4). The arithmetic coincidence,
not the descending idea, was the treading-water.

Fix: use ONE cell (head, uniform reach) for every coda bar instead of head/tail alternation. Uniform
reach makes each bar's top track the falling degree, so the coda opens a step lower each bar -- a
descending scale SEQUENCE, not the same staircase twice. Verified (seed 1000): coda tops now
21->24 = D6, C#6, B4, A4 (each a step below its neighbour); 26 bars, 306 notes, key_corr 0.903, NO
duplicate bars; reprise (bars 19-20) and the arch unchanged. `_distinct` still guards; `tail` still
used by the breath branch.

Bob blind re-gate (isolated, .note + rubric only): "Fit to play... bars 21-24 are a four-bar
descending sequence -- directional, motor intact... it drives to the close, it does not tread
water" (read the exact stepping-down peaks D6, C#6, B, A). Residual Bob notes are pre-existing or
already-decided: the mid-piece plateau (untouched), the octave-transposed refrain (operator-endorsed,
committed @1d5f880d), reused breath figures (untouched), steep final brake (Task 3 cadence, deferred).

FLAC rendered (violin_duo) to d:/downloads/serenda/violin_rondo_perpetuo_D_1000/ and sent for
audition. Uncommitted; awaiting operator ear + commit approval. Follows @1d5f880d.

File: src/composition_model/rondo_perpetuo_support.py (_bar_material coda branch + docstring).
