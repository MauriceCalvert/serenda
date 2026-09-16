## 2026-09-16 (23:51) — Tonal answer mutates only the head's structural dominant (Bach-measured); frames re-swept; UNMERGED, blocked by #0464 and #0463

Continuation item 1a: the bar-2 answer bend in every seed-1000 minor invention. Branch s/sg-pair-spelling-blind, NOT merged.

Root: `counterpoint.answer` mutated every head note of degree 5, 6 or 7 to the fourth, and called a subject tonal whenever 5 appeared in its head. With subject_Am_2_206 (head 1 2 3 4 5 6) the answer became 5 6 7 1 1 #1: a repeated note, then a chromatic slide.

Bach (canonical.db, P1 imitative windows; script output/answer_rule/measure_swap_position.py): 12 of 14 opening 5s mutate, 3 of 50 passing 5s, and the neighbours of a mutated 5 keep the fifth (BWV 866 5 6 5 -> 1 3 1; 867, 885, 889). New rule, `counterpoint.answer.tonal_notes`: a head degree 5 that is the first note or touched by a leap (pitch levels) takes the fourth; everything else takes the fifth; tonal iff such a note exists. `opening_degree` is dropped from the answer API. The catalogue writer now answers with the row's kopfmotiv (it used 2 and wrote a different answer than the compose path). The stretto-vs-answer gate sounds the answer's own exact-transposition accidentals (it dropped them, contradicting #0436).

Predictions: R1 MISSED (6-7% of tonal rows become real, not 30-60%: the composed heads mostly open on or leap to 5); R2 held (no real row becomes tonal); R3 held (fourths per tonal answer 905 -> 486); R4 held (subject_Am_2_206 -> real). The re-rank report showed prizes 72 -> 41 and 47 -> 22 against a master baseline of 72 and 47 (unchanged): a prize must stretto against its answer, and many did so only against the mis-mutated one. Explained, not tweaked.

Re-swept all three frames (output/answer_rule/sweeps; same pair counts as #0436's runs): invertible 1-bar grails 72 -> 33, line frame 47 -> 16, 3-voice 283 admitted. Promoted into the worktree only.

Confirming composes (output/answer_rule/regress): P-c HELD, Dm bar 2 answer A3 B3 C4 D4 E4 F4 B3 E4, the exact transposition. Invention Dm, Cm, C and duetto Dm have 0 errors. P-b MISSED: invention Am/1000 and Gm/1000 REFUSE on #0464 (no exposition octave: the countersubject over the corrected answer runs past the compass top in high keys). HARD STOP, not merged. Also newly audible: the Dm bar 2 cross_relation (the stored CS F#5 against the answer's F4, beat 3.5), which is #0463's same-moment clash, now reported by tonight's checker fix. The weaver-anchor regression recipe in memory is stale (the stems are not in master's 3-voice frame either); weave imports nothing from counterpoint.answer.

Ready to merge once #0464 (exposition register seated as one decision, ear-gated) lands. #0463 should follow, since the corrected answer exposes it.
