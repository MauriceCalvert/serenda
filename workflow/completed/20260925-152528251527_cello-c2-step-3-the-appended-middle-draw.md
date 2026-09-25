## 2026-09-25 (15:25) — cello C2 step 3: the appended middle draw

Commit f55728d67 on s/cello-c2 (SYNTHESIS.md S12 step 3). The frame draw appends one choice after the head over
the mode's middle pool (FrameRules.middles; a slice with no pool = one empty option); frame_draw keeps an optional
section only when the drawn middle names it. Loader refusals: empty pool, duplicate options (as sets), a role twice,
a stray key, an option naming an unknown role, a home-opening section or one not sounding in every timing. The
harness enumerates the middle axis. APPEND LAW held: 200 seeds per mode per genre draw the same metre, timing and
head with and without the pool. Screens: violin 24/24 0 bytes; violin 24-tonic census identical (72 placed, 64 on
#1, 402 skipped, 3,012,450 walks); targeted tests all green, no earlier id changed.
