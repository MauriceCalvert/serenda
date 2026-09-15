## 2026-09-15 (21:08) — Subject rule (>=6 notes, rhythm variety) + density-neutral complex 1-bar library promoted

Operator heard subject_C_43_117 (four crotchets, degrees 1-4-6-3, drawn by the density-neutral library for invention C/1000, whose episode free tail was then rejected under L030) and ruled it "unacceptable, shouldn't even be generated": a composed subject has at least six notes and at least two note values before its held close (a6809cce, counterpoint.gesture_legal, every composed subject). Ear evidence behind the floor: five-note subjects won 1 of 10 blind comparisons, six-note 1 of 7, seven-note 5 of 11. Canon and canon_engine C/1000 compose byte-identical; 83 targeted tests pass.

Attribution before the rule: master code + the previously committed library composes invention C/1000 clean (drew prize_C_80_78, matching the computed draw), master's episode/imitative diffs were comment-only, so the draw was the cause.

Re-swept the complex 1-bar frame under the rule (output/subjects_complex_v3, 400 units, 0 failed, 9 min at 32 workers). Predictions fixed before the run all held: every logged survivor comes from the new-rule composer (2988/2988); no listed or prize row breaks the rule; listed rows average 8.68 notes (v2 8.18, the first complex frame 6.79), minimum 6; grails 70 (v2 87, first complex frame 134); listed rich rows 9.05 against their 8.90 pool. Promoted into data/counterpoint/subjects/4-4_1bar_bar_2v (provenance a6809cce, head_rhythms corpus).

Confirming composes on the promoted frame: invention C/1000 0 errors (drew prize_C_98_39). Duetto C/1002 FAILED -- episode bar 7 (rep 0), no rhythm transform yields a clean two-voice texture (L030) -- on grail prize_C_91_18 (eleven notes, a legal subject); the same seed composed on the previous library's prize_C_3_04. Same class as #0377/#0378 (subject developability in the episode); recorded in #0377's coverage. Operator ruled: promote now.

Next (ruled): an `invertible` genre flag -- invention false, a countersubject chosen for line quality in its own library frame; duetto and sinfonia keep the certified path.
