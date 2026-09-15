## 2026-09-15 (17:02) — Subject library repair step 2: blind prize-demo ranking -- complex 13/20 winners, current joint library 0/20; 5-note subjects lose

Step 2 of d:\downloads\serenda\subject_library_repair_handoff.md, worktree s/subject-library-repair (step 1 landed @cfd6d3e3).

Operator rulings (2026-09-15): the "not catchy" verdict was formed on the prize demo .mid files, so the blind ranking used that surface (subject, countersubject, exchanges, strettos at 110 bpm) -- composed pieces were dropped from step 2 ("why are you rendering pieces when I'm supposed to audition subjects?"); audition file names random; 1-bar frame only; 10 current vs 10 complex prizes per mode; the open S2 product-B invention gate folded in; sinfonia skipped.

Sweep: --product complex, 1-bar, both modes, 100 seeds, 400 units, 37 min, 0 failed units: 77,866 pairs, 4,197 subjects (4,002 all-three), 228 self-stretto, 590 mirror, 134 GRAIL. Header subject_source {complex, mixed, inventions}.
Falsifiers (fixed before the sweep; distribution over seeds; listed span): F1 head cell recurs, median seed 0.33 < 0.4 FAIL (Bach 0.42; by note count 5:0.00 6:0.17 7:0.36 8:0.63); F2 off-beat 16th endings 0 PASS; F3 every seed's mean run <= 4.5 FAIL (one seed 5.0; median 2.76; long runs are bare 5-note scale heads, 39 of 41 run>=5 rows are scale class); F4 median step share 0.45 PASS; F5 tuneful heads median 0.60 PASS. Operator ruled audition anyway.

Blind ranking (keys in the worktree output\step2_blind_keys): major winners 6670f4 c2f4e9 810469 f8a782 31fab0 2a14ca 02ea94 -> all 7 complex; minor winners feec43 bce7bd bc7056 3172a9 13dd83 0d28c5 -> all 6 complex. Current joint library: 0/20. Complex: 13/20. Operator: "honestly, none are stunning".
Among complex subjects: 5 notes 1 win / 5 losses; 6 notes 3/0; 7 notes 6/1; 8 notes 3/1. Every 5-note arpeggio lost; the one bare 5-note scale-run head lost; hammer 3/3, octave frame 4/6, scale 3/4. The same pitch shape [0,7,9,11,11] won in minor and lost in major (N=20: suggestive, not proof).

Reading: the ear gate passes (new frame ranks higher; S2 product-B invention gate passed). The losers are thin 1-bar subjects -- the handoff's step-4 condition. Not yet promoted. Outstanding before promote: the bare-scale-head refusal (design 4.2 step 1) is unbuilt. Found in passing, pre-existing, filed: #0377 duetto C/1000 free tail rejected, #0378 duetto C/1001 pedal artefact overlap (both reproduce on 5a93f623). 2-bar complex sweep still running (falsifier record only).
