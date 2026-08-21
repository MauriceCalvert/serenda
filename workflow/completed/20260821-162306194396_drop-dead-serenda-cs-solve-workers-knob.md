## 2026-08-21 (16:23) — Drop dead SERENDA_CS_SOLVE_WORKERS knob

Removed the dead SERENDA_CS_SOLVE_WORKERS env var + set_solve_parallelism.
Its only reader (subject_generator.solve_pool, the OLD kopfmotiv engine's shared
CP-SAT thread pool) was deleted in the SG retirement @128812bf; nothing has read
the var since. The DCP draw path (counterpoint.solve_drawn) loops sequentially
and never used it. Removed the setter + call (subject_dcp_pool/subject_dcp_run)
and 3 dead env writes (compose_run, genresamples_pool, allgenres_survey); their
BLAS-thread pinning stays. No behaviour change (no reader). Sweep smoke-run
green. Landed @96b49635; master + maurice ff'd; worktree pruned.

Diagnosis that prompted it: operator saw 8% CPU on a --skeletons --length-bars 1
--harmonic-rhythm bar sweep with --workers 16. Root cause: that frame enumerates
only 2 skeletons (I, i) -> 2 sweep units -> at most 2 worker processes -> ~2/48
cores. Parallelism is per-UNIT only (solve_drawn is single-threaded, num_workers=1).
Fix for a 1-bar deep sweep: use a SEED sweep (drop --skeletons, --seeds N gives
modes x N units) with --workers = core count.
