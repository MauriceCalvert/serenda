## 2026-09-22 (22:33) — #0508: the ruled period widening is BUILT and REVERTED -- 20 of 21 admitted, 0 of 1920 notes moved

The 2026-09-22 ruling ("widen to admit the period case", gated by all 21 admitted) was
implemented to its criterion and reverted under E011, which landed the same day.

REPRODUCTION held exactly: the live prefix-contour test refuses BWV 807, 872, 926, 996 of the
21 pairs in data/mined/preludes/figure_inventory.yaml. 17 admitted.

THE RULE: one disjunct on the RHYTHM axis, `is_tiling(cell.durations, head.durations)` --
figure_inventory's own predicate, hoisted to theory/rhythm_period.py so the mine and the gate
could not drift. It admits the three PERIOD cases (807, 872, 926): 17 -> 20 of 21.

IT SEPARATES FROM REFUTATION 3 STRUCTURALLY, not by a threshold: appending a note takes n
durations to n+1, never a multiple of n, so a subdivision can never tile. Measured over both
committed pools, every cell as a head against every derivation: ZERO newly admitted, sub+/sub-
included. Both recorded refuted cells stay refused.

BWV 996 NOT forced. A modal-note-value disjunct admits it and newly admits exactly six
derivations, all six sub+/sub- -- refutation 3's own cell. A note-count threshold (>= 2 apart)
separates them and is the refuted rule with a band drawn round it. 20 of 21 is the honest
ceiling.

E011 SCREEN: 0 of 1920 notes moved, 5 of 5 pieces bit-identical (C/1000, Am/1001, Bb/33, G/7,
Dm/512). Zero by construction, not by luck -- every verb in derived_companions preserves the
head's duration sequence, so no rhythm gate can bite until a period-changing derivation exists.

BOB, blind on prelude C/1000 (0 errors): NOT fit to be auditioned. "One figure, ~34 statements"
is now his WORST fault, up from second worst -- and it did not move, because nothing moved. His
root cause re-points the finding: "it is not a variety problem -- it is a continuity problem ...
give the lower voice motion where the upper voice holds."

THE STANDING CONCLUSION: the companion DRAW is not where the figure-variety fault lives. The
derivation VOCABULARY bounds the companion, not the admission test. Tree reverted; the exact
three-line change is recorded in the finding's Progress 2026-09-22 section.
