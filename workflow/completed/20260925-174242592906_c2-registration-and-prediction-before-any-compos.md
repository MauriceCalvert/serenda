## 2026-09-25 (17:42) — C2 registration and prediction, before any compose

**C2 registration and prediction, before any compose** (`docs/Tier3_Design/cello_prelude_passage.md` S11.3, on
`s/cello-c2` at `f35c20ac7`; evidence `output\c2\build\registration\`, prediction `output\c2\build\prediction_c2.txt`
written first).

No registered pair (E 1002, F minor 1006, E-flat 1012, F-sharp minor 1002) and no alternate was composed. Everything
was derived:
- the L1 Frame lines through the compose's own brief, its scoring and the Form's `plan_spine`, the harness's
  placement asserted equal;
- the walk and surface censuses, exact;
- the FIXED bars, exactly, by the surface census's own programme collecting every writing of every bar (the sets and
  notes equal the expectation file's 200-stream `registered.bars`);
- the landmark lists, from the committed `landmark_hits` on the L1 Frame lines plus the departures' fixed voicings.

The confirmation: 14 NON-registered probes (the next two seeds of each pair's and alternate's combination, same key),
composed once each with read_compose.sh's command, plus the anti-copy CLI. All 14 equal the registration: the frame
lines, every fixed bar by MIDI, the emitted summit, 0 errors, 0 HARD, the LANDMARK lines exactly.

Registered:
- A: E 4/4 late h1 [M3, M4], 30 bars / 471 notes, #181.
- B: F minor 3/4 early h2 [M3], 25 / 295, #6.
- C: E-flat 3/4 early h1 [M3, M4], 25 / 295, #1.
- D: F-sharp minor 4/4 early h1 [M3, M4], 25 / 391, #1.

Landmarks:
- A: home 7-11 1012/1 22-29; M4 21 1012/1 7.
- B: M3 15 1010/1 13 (its first).
- C: four 1010/1 rows (statement 2-6, M1 7, approach 18-21, arrival 22-23).
- D: M1 7 1012/1 7; M2 9-13 1012/1 12-15; M4 16 1007/1 6.

Alternates: F-sharp 1002 (#271, none), A-flat 1012 (#1, NEW `M3 14-14 BWV 1008/1 6-6`), G-sharp minor 1002 (#6,
none); B has none. It was found that G-sharp minor could not engrave; that was fixed at source in `f35c20ac7`.

Prediction: B FIT (~0.75); A (~0.05), C (~0.25) and D (~0.10) NOT FIT. Expected FIT ~1.15; P(3 of 4) ~0.03. The
likeliest route to stop 9 is C's certain lurch Eb2->A2 (6->7), which S5a made heavier. C2 is predicted NOT to land.
The session's decision is quoted: "C2 lands on master only if the rule holds, else stays on s/cello-c2 and C3
follows."

Also written: the COPIED adjudication (S7.14's rule; B's list has no alternate), the credited items at risk and the
watch items, and nine hard stops for the read.

Doc only: no code moved in this commit (the tree's code is `f35c20ac7`'s, whose violin screen was 24 of 24 files 0
bytes).
