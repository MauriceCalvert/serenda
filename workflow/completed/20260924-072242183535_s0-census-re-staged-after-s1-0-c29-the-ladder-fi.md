## 2026-09-24 (07:22) — S0 census re-staged after S1.0 C29: the ladder fires on no prelude/toccata plan

S0 census re-staged after S1.0 C29 (2d07bc979), as that entry predicted; the census refuses an uncommitted draw path, so it runs after the commit.

Moved, and only in C29's eight predicted plans (prelude 1, 7, 10, 13, 14, 17, 24; toccata 8): ladder.yaml -- the ladder fires on no prelude or toccata plan (every S0 firing was apex_supremacy on the walk, now refused where the seat is chosen); seat_clearance.yaml -- those plans' rows re-seat, re-octave 4 -> 10 of 909 (prelude 10: 0 -> 1, prelude 24: 3 -> 4, toccata 8: 0 -> 4), predictions.yaml's band row .004 -> .011, verdict still yes (<= .05); solo.yaml -- prelude 14's solo block seats inside at 55/48 (was 43/48); provenance.json the run. Every band verdict, the S1 seed set, prelude_arch, invention and every other row byte-identical; self-checks 3,855 applications, none failed.

The re-octave rise is Chaz's class (c) in the C29 entry: the walk back at its own (higher) seat is re-octaved by the render's clearance filter more often, the S1.3 clearance question, unchanged in kind.

Docs: prelude_voices.md S10 S0 -- a 'Census re-staged 2026-09-24' bullet beside the 09-23 one, and the outcome's (i)/(ii) carry the post-C29 figures. Tests: the census, code-state, plan-read and readme-drift tests green (83).
