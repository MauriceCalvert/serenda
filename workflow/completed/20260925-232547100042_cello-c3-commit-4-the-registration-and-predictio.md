## 2026-09-25 (23:25) — cello C3 commit 4: the registration and prediction, before any compose (S12.3)

C3 commit 4 (SYNTHESIS S10): the registration and prediction, `cello_prelude_passage.md` S12.3, written on
s/cello-c2 at a537c8cce before any compose of a registered pair. C2's S11.3 method run on C3's tree
(output/c3/build/registration/): register.py (the draw lines; the L1 Frame lines through plan_spine; the exact walk and
surface census with C3's copy laws; the exact FIXED bars by the census's own DP over C3's rank state (local, heard);
the derived landmark lists), check_expect.py, seams.py, probes.sh (14 NON-registered probes composed once each, with
the anti-copy CLI on canonical.db) and compare_probes.py (14 of 14 equal: frame lines, departures, fixed bars by MIDI,
Faults, LANDMARK lines).

Registered: the four pairs' draws, placements, pins, regions and five L1 Frame lines are C2's verbatim; walks
700 / 1,100 / 588 / 1,100; the fixed-bar sets C2's, one bar per piece moved (the arrival's first: A 27, B 21, C 22,
D 22, the fresh entry), equal by MIDI to the expectation file's registered.bars; the landmark lists C2's, taken from
two probes per pair that agree. The alternates re-measured without composing them (F# 1002 none, Ab 1012 `M3 14 1008/1
6`, G#m 1002 none); Ab 1012 was composed as a probe in C2 (S11.3) and by nothing since (the C3 study's and designers'
censuses drew its compose stream in memory, counts only, on their own trees). E2's one in-memory run of
solo_line_passage_test.py on its variant tree is disclosed. The COPIED rule (S7.14) and B's no-alternate branch; the
31 credited items with their guards (four at risk: A (g), B (f), B (g), C (g)); SYNTHESIS S9's seven risks; the watch
items; nine hard stops, item 9 being S7.14's stop-9 category.

Prediction (output/c3/build/prediction_c3.txt, written first): A NOT FIT .07, B NOT FIT .2, C FIT .5, D NOT FIT .12;
expected ~0.89 of 4; P(3 or more) ~.022 (SYNTHESIS S12's ~.01 recomputed). Copies left at Bob's bars: A 4, 5, 6; C 4,
5; D 5; plus the unnamed A 23 and C 18. The session's decision: "C3 lands only if the rule holds, else it stays on
s/cello-c2." Predicted not to land.

Gate (doc-only commit): violin screen 24 files 0 differ vs master; cello probe screen 48 files 0 differ vs a537c8cce;
the targeted gate all green at gate c3fix's counts (solo_line_passage_test.py not run before this commit, the
passage census's four registered lines deselected, reach_unregistered REACH OK); validate OK. No registered pair or
alternate composed; no finding filed.
