## 2026-09-21 (17:32) — The tonal answer stops flattening a climb, and #0489's premise dies

#0510 and #0489 taken together, as the operator's 2026-09-21 ruling required: ONE corpus read of
Bach's answers, then one rule.

THE MEASUREMENT. `tools/mine_tonal_answer.py` -> `data/mined/_corpus/tonal_answer.yaml`, over the
countersubject mine's own 78-movement population (inventions, sinfonias, WTC fugues). 53
expositions pair subject against answer note for note; 24 of them are tonal answers, 357 answered
intervals. Committed, because the 2026-09-16 measurement's scripts were destroyed by a
`worktree remove --force` and its two numbers could not be re-derived. Validated against a piece I
could check independently: BWV 847's answer comes out G F# G C E-flat, which is what Bach wrote.

THE RULE, spine plus partners, n/n. SPINE: Bach's tonal answer never flattens the subject's own
move into a repeated note -- 1 of 357 intervals, and that one (BWV 876) is the mirror case.
Partners: the fourth is a contiguous RUN (22 of 24 answers hold exactly one; 21 of 26 runs are a
single note); a run NEVER begins on a rising step (0 of 26) -- it begins at the subject's first
note (12), at a leap (10), at a falling step (3) or at a repeat (1); an opening degree 5 is
answered at the fourth 10 of 10, a tonic opening 0 of 11.

`counterpoint.answer.tonal_notes` now drops any fourth run whose ENTRY would flatten a rising step.
#0510's subject `C D E F G | B D` has no other structural dominant and no legal run reaches its
crest, so the whole answer is REAL: bar 2 is now `G3 A3 B3 C4 D4 F#3 A3`, the real fifth where it
repeated C4.

WHAT THE CORPUS KILLED. Bach's OTHER repair -- carrying a run forward over an exit that would
flatten a FALLING step (BWV 870 answers 5 4 5 1 with 1 7 1 5) -- is deliberately NOT written. It
would have changed `prize_C_17_00`, the control named in #0510 itself, which blind Bob read as
"Orthodox, and right". The ear outranks the count. Recorded in the module docstring and the library
readme so it is not re-proposed.

#0489 IS WONTFIX, PREMISE REFUTED. It asked whether Bach's answer may change the head's first
interval CLASS. He does: opened 7 of 24, closed 6, kept only 11 -- and on its exact shape (an
opening 5 then a step up) he mutates the opening note alone 4 of 4 (BWV 848, 856, 857, 861).
Bob's second sentence, the tritone outline, was measured too: 1 of 24, and that one (BWV 858) is
the identical mechanism. Both halves are things Bach does.

A CACHE FIXED AT SOURCE. The change moves 163 of 3778 library rows' answers, and 8 of them were
stamped `answer_clean: True` while their transported countersubject now carries a hard fault
against the answer they sound. `subject_dcp_render.pair_from_survivor` no longer reads that stamp:
it RECOMPUTES the verdict (1.8 ms a row), which also covers every pre-stage-D frame. The selection
fixtures that had used the stamp as a test double now carry countersubjects that genuinely are, or
are not, clean. The only stale artefact left is the certified stretto set of 9 rows, which joins the
re-sweep already owed for the stretto gate's own relaxation.

PIPELINE. Both pieces error-clean (E010): the #0510 repro duetto 0 errors / 3 warnings, invention
C/1000 0 errors / 5 warnings. Blind Bob refuses BOTH -- and neither refusal touches the answer.
On the exact cell he had ranked the flattened crest FIRST on 2026-09-20, he now lists the
exposition under earned credit: "bars 1-2, a correctly made exposition". On the invention he calls
bar 2 "a proper tonal answer -- the third note adjusted to C rather than D", which is a
leap-reached degree 5 the rule keeps. His refusals are form, octave doubling in the episodes,
literal bar repeats and spelling -- every one of them an already-open finding (#0496, #0499, #0439,
#0413, #0415), none reachable from `counterpoint.answer`.

Commit is NOT made to master or maurice; the branch is `s/f0510-ans2` and the operator's approval
to land is still owed.
