## 2026-08-19 (16:42) — Prelude figure pool mined corpus-wide (4 -> 26 cells)

Landed a3a6b5d6 (master; maurice ff'd; worktree s/prelude-cell-pool pruned).

DEFECT: prelude seeds 1001 and 1002 drew the SAME running figure and sounded identical,
because motion_preludes_cells.yaml drew from only the ~20-movement motion-prelude slice and
yielded 4 cells (~3 reachable in 4/4), so two seeds collided ~1/3 of the time.

CHANGE: reconceived the prelude figure pool as EVERY canonical.db movement's invariant cell
(the existing tiling-certified mine, extract_cell_vocab, over all 1313 movements), filtered to
prelude-suitable RUNNING figures via a new selection module
src/analysis/device/prelude_suitability.py -- density >= 8 notes/bar, short-note fraction >= 0.6,
coverage >= 0.15, and no held note (>= half the bar). New deterministic tool
tools/corpus/build_prelude_cells.py mines + filters + dedups by figure + emits the pool.

RESULT: 1313 movements -> 281 invariant cells -> 27 suitable -> 26 in the pool (was 4). Sources
now span 553/850/872/924a preludes, 978/984/982/973 concerto transcriptions, Goldberg variations,
598 pedal etude, 846. Reachable in 4/4 ~= 15, so two-seed collision dropped ~1/3 -> ~1/15.
Audition: 5 distinct preludes rendered (598/850/846/924a/530), operator-approved by ear.

Thresholds are operator-chosen (canonical-only scope, cov >= 0.15) and grounded in the four
exemplar cells (846/847/850/872); the held-note rule dropped BWV 362 (a chorale melisma).
Falsifiable suitability tests ship a reject fixture per floor + a regression guard that all four
exemplars survive. M008: prelude_suitability split to its own module rather than grow
extract_cell_vocab past its grandfathered baseline (extract_cell_vocab left unchanged).

RESIDUAL (not blocking): collisions are rare but non-zero at pool ~15 (inherent to independent
seeded draws). Two levers if wanted -- (a) mine the 4 legacy DBs (handel/scarlatti/telemann/
vivaldi) for ~2-5x pool, needs a legacy-schema + key adapter; (b) batch-dedup in the compose
pipeline (distinct cells across a --seed batch) -> zero in-batch collisions. prelude_arch's
preludes_cells.yaml stays per-slice (unchanged).
