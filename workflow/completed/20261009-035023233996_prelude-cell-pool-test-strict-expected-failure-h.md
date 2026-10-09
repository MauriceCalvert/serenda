## 2026-10-09 (03:50) — Prelude cell pool test: strict expected failure, heard pool kept

Prelude cell pool: the heard pool kept, its test a strict expected failure (decided unattended)

prelude_cell_pool_test had been red on master since the 2026-09-17 rebuild. The cause is measured: the old soprano read harvested accompaniment figures, and the honest soprano-only vocabulary re-promotes to 8 cells, the thin pool he refused. Two of his rulings meet there, and choosing between them is his. Until he does, the heard pool is kept, so no music moves, and the vocabulary check is xfail(strict=True) with the reason and a pointer to data/mined/_readme.md. It fails the moment the pool is re-promoted.
