## 2026-10-09 (02:52) — Prelude cell pool drift measured; re-promotion refused (8 cells)

Prelude cell pool drift measured: the vocabulary shrank 46 -> 22 at the 2026-09-17 rebuild; re-promotion refused (8 cells)

prelude_cell_pool_test fails on master because the live pool (promoted 2026-09-16 from a 46-cell vocabulary) is not rows of today's vocabulary. The vocabulary shrank at the 2026-09-17 corpus rebuild (b5c6baace): 25 preludes lost their invariant cell (through-composed exclusions 50 -> 73) and one gained (1010). The promotion tool says to rerun it after a re-mine. Rerun now, it yields 8 cells, under the test's own floor of 30 (the thin pool the operator ruled against on 2026-08-19), and moves every prelude 82-100%. It was reverted: the operator-heard pool stays. The cause is the cell extractor's invariance on the rebuilt corpus, the prelude lane's. Recorded in data/mined/_readme.md. No finding was created (ask first).
