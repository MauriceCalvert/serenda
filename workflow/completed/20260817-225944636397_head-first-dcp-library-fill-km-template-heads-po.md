## 2026-08-17 (22:59) — Head-first DCP library fill: km-template heads, pool, band-normalised score, diversity sample

Session 3 of the counterpoint-solver rewire (worktree s/dcp-solver-rewire), resolving the
S11.6 handoff list of docs/Tier3_Design/counterpoint_solver_legal_set.md:

1. Head rhythms bound to the km-template catalogue (theory.rhythm_km_templates.
   km_template_catalogue -> counterpoint/head_rhythms.py); the 4^n shape x rhythm product
   is deleted.
2. Score-and-keep-a-pool (counterpoint/head_pool.py): top KOPFMOTIV_MIN_POOL shapes,
   round-robin stratified across note counts, rhythms cycling the catalogue, tied score
   bands drawn on the unit seed (lexicographic ties had filled the pool with (0,-5,...)
   falling-sixth openers).
3. Length-bias fix (counterpoint/select.py): richness components normalised by the head
   band ceiling; falsifiers pinned both directions in select_test.
4. Head-first continuation: SolveFrame.head + counterpoint/law_head.py pin the head's
   onsets/durations/contour; tail + CS grown by the solver. Bridge loops the pool per
   invertibility mode (PER_MODE_LIMIT now the total per-mode budget across the pool).
5. Diversity sample (solve.sample_pairs, the S7 diversity mode): random stepwise-biased
   melodic-walk anchors via advisory CP-SAT hints replace the enumerate DFS prefix that
   surfaced static drones. Conformance suites keep the exact enumerate walk.
6. The lean catalogue now records the REAL harmonic skeleton (collect_pairs ->
   DcpSubjectResult.skeleton -> CatalogueEntry.harmonic_skeleton), not the per-bar
   heuristic annotation.

Confirming 1-bar runs (--skeletons, both modes, 2 units): first run 397 pairs / 261
invertible / 16 prizes confirmed the head pinning end to end but measured droning tails
(enumerate DFS corner) and the skeleton-annotation lie; after the fixes: 400 pairs, 325
invertible, 269 all-three, 41 stretto, 32 PRIZES, ~4 min. Residual, understood and
recorded in S11.8: tails still carry repeated degree-4 runs where an anchor is infeasible
(CP-SAT repair falls to the domain minimum = subject compass floor F3); tail quality is
the deliberately deferred S11.3 refinement -- operator direction wanted (tail-interest
selection axis vs co-anchored sample).

Targeted tests: 42 passed (conformance suite + head/pool/select/sample/law_head + bridge
+ lean entry). validate.py green. Demos in output/subjects_dcp_headfirst; top ranked +
prize .mid copied to d:\downloads for audition. NOT committed -- awaiting operator.
